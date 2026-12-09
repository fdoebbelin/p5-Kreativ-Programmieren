"""Prüft die Lektionen: als Notebook ausführen, dann jeden Sketch im Browser laden.

Aufruf aus dem Kursordner:

    uv run --group pruefen playwright install chromium      # einmalig
    uv run --group pruefen python werkzeuge/pruefen.py [--browser firefox] [lektion.md ...]
    uv run --group pruefen python werkzeuge/pruefen.py --seit origin/main

Ohne Dateinamen werden alle Lektionen geprüft. Mit ``--seit`` nur die, die
seit dieser Version betroffen sind (Regeln in ``werkzeuge/auswahl.py``).

Schritt 1 prüft den Aufbau: Erlaubt sind nur Codezellen mit ``%load_ext p5magic``
oder ``%%p5``. Lesebeispiele gehören in ```javascript-Blöcke innerhalb von
``<!-- #region -->``, sonst macht Jupytext ausführbare Zellen daraus.

Schritt 2 führt jede Lektion mit dem Python-Kernel aus, wie JupyterLab es täte.

Schritt 3 nimmt die Ausgabe jeder ``%%p5``-Zelle, also genau das iframe, das
im Notebook erscheint, und lädt sie in einem headless Browser. Dort läuft der
Sketch kurz, die Maus fährt über die Leinwand und klickt, einige Tasten werden
gedrückt. Als Fehler zählen Meldungen in der Ausgabezeile unter der Leinwand
und eine fehlende Leinwand (außer bei Sketches mit ``noCanvas()``).

Dateien aus ``medien/`` lädt der Kurs über jsDelivr aus dem main-Zweig. Bei
der Prüfung kommen sie stattdessen aus dem Arbeitsordner, damit auch neue
Medien eines Pull Requests geprüft werden. Kamera und Mikrofon liefern ein
Testbild und einen Testton.

Läuft das Skript in GitHub Actions, erscheinen Fehler als Anmerkungen an der
jeweiligen Datei, und eine Übersicht landet in der Zusammenfassung des Laufs.
Bilder der fehlerhaften Sketches liegen danach im Ordner ``pruefung/``.
"""

import argparse
import asyncio
import os
import re
import sys
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import jupytext
from nbclient import NotebookClient
from playwright.async_api import async_playwright

KURS = Path(__file__).resolve().parent.parent
BILDER = KURS / "pruefung"
MEDIEN_URL = re.compile(r"^https://cdn\.jsdelivr\.net/gh/[^/]+/p5-Kreativ-Programmieren@main/(medien/.+)$")
IN_ACTIONS = os.environ.get("GITHUB_ACTIONS") == "true"

# Gleichzeitig geöffnete Seiten: höchstens 4 und nicht mehr als Prozessorkerne.
# Ohne Grafikkarte zeichnet der Prozessor auch WebGL, und schwere 3D-Sketches
# brauchen dann einen Kern für sich.
PARALLEL = max(1, min(4, os.cpu_count() or 1))
# Höchstdauer für einen Sketch. Hängt einer (etwa in einer Endlosschleife),
# zählt er als Fehler, und die Prüfung geht mit den übrigen weiter.
ZEITLIMIT = 120

CHROMIUM_ARGS = [
    "--use-fake-ui-for-media-stream",
    "--use-fake-device-for-media-stream",
    "--autoplay-policy=no-user-gesture-required",
]
# Firefox: headless ohne Grafikkarte (etwa auf GitHub-Rechnern) bekommen die
# WebGL-Sketches der Module 50 und 51 keinen WebGL-Kontext. Auf einem Rechner
# mit Grafikkarte läuft die Prüfung auch in Firefox vollständig.
FIREFOX_PREFS = {
    "media.navigator.streams.fake": True,
    "media.navigator.permission.disabled": True,
    "media.autoplay.default": 0,
}


# ---------- Schritt 1 und 2: Aufbau und Ausführung ----------

def aufbau_pruefen(notebook):
    fehler = []
    for nummer, zelle in enumerate(notebook.cells):
        if zelle.cell_type != "code":
            continue
        quelle = zelle.source
        if quelle.startswith("%%p5") or quelle == "%load_ext p5magic":
            continue
        fehler.append(f"Zelle {nummer}: unerwartete Codezelle {quelle[:40]!r}")
    return fehler


def ausfuehren(lektion):
    """Führt die Lektion aus und liefert (Fehler, Liste der Sketches)."""
    notebook = jupytext.read(lektion)
    fehler = aufbau_pruefen(notebook)
    try:
        NotebookClient(notebook, timeout=60, resources={"metadata": {"path": str(KURS)}}).execute()
    except Exception as e:  # noqa: BLE001 – jede Ausnahme ist ein Prüffehler
        return fehler + [f"Ausführen gescheitert: {str(e).strip().splitlines()[-1]}"], []
    sketche = []
    for nummer, zelle in enumerate(notebook.cells):
        if zelle.cell_type != "code" or not zelle.source.startswith("%%p5"):
            continue
        for ausgabe in zelle.get("outputs", []):
            if ausgabe.get("output_type") == "error":
                fehler.append(f"Zelle {nummer}: {ausgabe['ename']}: {ausgabe['evalue']}")
            if ausgabe.get("output_type") == "stream" and ausgabe.get("name") == "stderr":
                fehler.append(f"Zelle {nummer}: stderr: {ausgabe['text'].strip()[:200]}")
        html = next((a["data"]["text/html"] for a in zelle.get("outputs", [])
                     if "text/html" in a.get("data", {})), None)
        if html is None:
            fehler.append(f"Zelle {nummer}: keine Ausgabe")
            continue
        _, _, code = zelle.source.partition("\n")
        sketche.append({"zelle": nummer, "html": html, "code": code})
    return fehler, sketche


# ---------- Schritt 3: im Browser ----------

class Seiten:
    """Kleiner Webserver für die Testseiten.

    Die Seite mit dem iframe braucht einen echten Ursprung (http://127.0.0.1):
    Kamera und Mikrofon gibt es nur in sicherem Kontext, und localhost zählt
    dazu.
    """

    def __init__(self, ordner):
        handler = partial(_StillerHandler, directory=str(ordner))
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        self.ordner = ordner
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def url(self, name):
        return f"http://127.0.0.1:{self.server.server_port}/{name}"

    def schliessen(self):
        self.server.shutdown()


class _StillerHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


async def medien_umleiten(route):
    treffer = MEDIEN_URL.match(route.request.url)
    datei = KURS / treffer.group(1) if treffer else None
    if datei is None or not datei.is_file():
        await route.fulfill(status=404, body="nicht im Arbeitsordner")
        return
    await route.fulfill(path=str(datei), headers={"access-control-allow-origin": "*"})


def zusammenfassen(meldungen):
    """Gleiche Meldungen (etwa aus jedem Mausklick) nur einmal, mit Anzahl."""
    anzahl = {}
    for m in meldungen:
        anzahl[m] = anzahl.get(m, 0) + 1
    return [m if n == 1 else f"{m} ({n}×)" for m, n in anzahl.items()]


async def sketch_pruefen(kontext, seiten, name, sketch):
    seite = await kontext.new_page()
    fehler = []
    seite.on("pageerror", lambda e: fehler.append(f"Ausnahme: {e}"))
    try:
        await seite.goto(seiten.url(name))
        rahmen = seite.frame_locator("iframe.p5-sketch")
        await seite.wait_for_timeout(1500)
        leinwand = rahmen.locator("canvas").first
        if await leinwand.count():
            box = await leinwand.bounding_box()
            if box:
                for fx, fy in [(0.2, 0.3), (0.5, 0.5), (0.8, 0.7)]:
                    await seite.mouse.move(box["x"] + fx * box["width"], box["y"] + fy * box["height"], steps=4)
                    await seite.mouse.down()
                    await seite.wait_for_timeout(100)
                    await seite.mouse.up()
                for taste in ["ArrowUp", "ArrowLeft", "ArrowRight", "ArrowDown", " ", "1", "2", "a"]:
                    await seite.keyboard.press(taste)
                    await seite.wait_for_timeout(60)
                await seite.wait_for_timeout(1000)
        elif "noCanvas()" not in sketch["code"]:
            fehler.append("keine Leinwand")
        fehler += await rahmen.locator("#ausgabe .fehler").all_text_contents()
        fehler = zusammenfassen(fehler)
        if fehler:
            BILDER.mkdir(exist_ok=True)
            await seite.screenshot(path=str(BILDER / f"{Path(name).stem}.png"))
    finally:
        try:
            await asyncio.wait_for(seite.close(run_before_unload=False), 10)
        except Exception:  # noqa: BLE001 – eine hängende Seite bleibt eben offen
            pass
    return fehler


async def im_browser(browsername, aufgaben):
    """aufgaben: Liste von (lektion, sketch). Liefert {(lektion, zelle): fehler}."""
    ordner = KURS / ".pruefseiten"
    ordner.mkdir(exist_ok=True)
    namen = []
    for i, (lektion, sketch) in enumerate(aufgaben):
        name = f"{lektion.name[:2]}_{sketch['zelle']:02d}_{i}.html"
        (ordner / name).write_text(
            '<!doctype html><meta charset="utf-8"><body style="margin:0">' + sketch["html"],
            encoding="utf-8",
        )
        namen.append(name)
    seiten = Seiten(ordner)
    ergebnisse = {}
    try:
        async with async_playwright() as pw:
            if browsername == "firefox":
                browser = await pw.firefox.launch(firefox_user_prefs=FIREFOX_PREFS)
            else:
                browser = await pw.chromium.launch(args=CHROMIUM_ARGS)
            kontext = await browser.new_context(viewport={"width": 1000, "height": 900})
            await kontext.route(MEDIEN_URL, medien_umleiten)
            sperre = asyncio.Semaphore(PARALLEL)
            fertig = 0

            async def eins(name, lektion, sketch):
                nonlocal fertig
                async with sperre:
                    try:
                        f = await asyncio.wait_for(sketch_pruefen(kontext, seiten, name, sketch), ZEITLIMIT)
                    except asyncio.TimeoutError:
                        f = [f"Zeitüberschreitung: keine Reaktion nach {ZEITLIMIT} s (Endlosschleife?)"]
                        print(f"  Zeitüberschreitung: {lektion.name}, Zelle {sketch['zelle']}", flush=True)
                    except Exception as e:  # noqa: BLE001
                        f = [f"Prüfung gescheitert: {str(e).splitlines()[0]}"]
                    ergebnisse[(lektion, sketch["zelle"])] = f
                    fertig += 1
                    if fertig % 25 == 0 or fertig == len(namen):
                        print(f"  {fertig}/{len(namen)} Sketches geprüft", flush=True)

            await asyncio.gather(*(eins(n, l, s) for n, (l, s) in zip(namen, aufgaben)))
            try:
                await asyncio.wait_for(browser.close(), 30)
            except Exception:  # noqa: BLE001
                pass
    finally:
        seiten.schliessen()
        for name in namen:
            (ordner / name).unlink(missing_ok=True)
        ordner.rmdir()
    return ergebnisse


# ---------- Bericht ----------

def anmerkung(lektion, text):
    if IN_ACTIONS:
        sauber = text.replace("%", "%25").replace("\r", "").replace("\n", "%0A")
        print(f"::error file={lektion.name},title=Prüfung::{sauber}")


def zusammenfassung(zeilen, browsername, fehler_gesamt, dauer):
    datei = os.environ.get("GITHUB_STEP_SUMMARY")
    if not datei:
        return
    kopf = "✅ Alle Lektionen in Ordnung" if not fehler_gesamt else f"❌ {fehler_gesamt} Fehler"
    text = [f"### Lektionen prüfen ({browsername}): {kopf}", "",
            f"Dauer: {dauer:.0f} s", "", "| Lektion | Sketches | Fehler |", "|---|---|---|"]
    text += [f"| {l} | {s} | {f or ''} |" for l, s, f in zeilen]
    with open(datei, "a", encoding="utf-8") as z:
        z.write("\n".join(text) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("lektionen", nargs="*", type=Path)
    parser.add_argument("--browser", choices=["chromium", "firefox"], default="chromium")
    parser.add_argument("--seit", metavar="REF",
                        help="nur Lektionen prüfen, die seit REF betroffen sind (siehe auswahl.py)")
    args = parser.parse_args()
    if args.seit:
        from auswahl import auswaehlen
        lektionen, grund = auswaehlen(args.seit)
        print(f"Auswahl: {grund}", flush=True)
        if not lektionen:
            return 0
    else:
        lektionen = args.lektionen or sorted(KURS.glob("[0-9][0-9] *.md"))
    start = time.monotonic()

    fehler = {}
    aufgaben = []
    for lektion in lektionen:
        f, sketche = ausfuehren(lektion)
        fehler[lektion] = f
        aufgaben += [(lektion, s) for s in sketche]
        print(f"{lektion.name}: {len(sketche)} Sketches ausgeführt"
              + (f", {len(f)} Fehler" if f else ""), flush=True)

    print(f"\nBrowser ({args.browser}): {len(aufgaben)} Sketches …", flush=True)
    ergebnisse = asyncio.run(im_browser(args.browser, aufgaben))

    gesamt = 0
    zeilen = []
    for lektion in lektionen:
        eigene = [(s["zelle"], ergebnisse.get((lektion, s["zelle"]), []))
                  for l, s in aufgaben if l == lektion]
        meldungen = list(fehler[lektion])
        meldungen += [f"Zelle {z}: {m}" for z, liste in eigene for m in liste]
        gesamt += len(meldungen)
        zeilen.append((lektion.name, len(eigene), len(meldungen)))
        for m in meldungen:
            print(f"  FEHLER {lektion.name}: {m}")
            anmerkung(lektion, m)

    dauer = time.monotonic() - start
    zusammenfassung(zeilen, args.browser, gesamt, dauer)
    print(f"\nErgebnis: {gesamt} Fehler in {len(lektionen)} Lektionen ({dauer:.0f} s)")
    return 1 if gesamt else 0


if __name__ == "__main__":
    sys.exit(main())
