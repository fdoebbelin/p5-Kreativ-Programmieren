"""Prüft alle Lektionen: als Notebook ausführen, dann jeden Sketch im Browser laden.

Aufruf aus dem Kursordner:

    uv run --group pruefen python werkzeuge/pruefen.py [lektion.md ...]

Schritt 1 führt jede Lektion mit dem Python-Kernel aus, wie JupyterLab es täte.
Schritt 2 lädt jeden %%p5-Sketch in headless Firefox, lässt ihn kurz
laufen, bewegt die Maus, klickt, drückt Tasten und meldet Fehler aus der
Ausgabezeile sowie fehlende Leinwände.
"""

import sys
import tempfile
import time
from pathlib import Path

import jupytext
from nbclient import NotebookClient
from selenium import webdriver
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

KURS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KURS))
from p5magic import _argumente, sketch_html  # noqa: E402


def sketches(notebook):
    for nummer, zelle in enumerate(notebook.cells):
        if zelle.cell_type == "code" and zelle.source.startswith("%%p5"):
            kopf, _, code = zelle.source.partition("\n")
            yield nummer, _argumente(kopf[4:]), code


def interagieren(browser):
    """Bewegt die Maus über die Leinwand, klickt und drückt Tasten."""
    leinwand = browser.find_elements(By.TAG_NAME, "canvas")
    if not leinwand:
        return
    ziel = leinwand[0]
    breite, hoehe = ziel.size["width"], ziel.size["height"]
    aktion = ActionChains(browser)
    for fx, fy in [(0.2, 0.3), (0.5, 0.5), (0.8, 0.7), (0.5, 0.9)]:
        aktion.move_to_element_with_offset(ziel, int((fx - 0.5) * breite), int((fy - 0.5) * hoehe))
        aktion.pause(0.15)
        aktion.click()
    aktion.send_keys("a").send_keys(Keys.ARROW_LEFT)
    aktion.perform()
    time.sleep(1)


def main(dateien):
    lektionen = [Path(d) for d in dateien] or sorted(KURS.glob("[0-9][0-9] *.md"))
    optionen = webdriver.FirefoxOptions()
    optionen.add_argument("-headless")
    # Für Sketches mit --kamera, --mikrofon und --mit sound: Firefox liefert
    # ein Testbild und einen Testton, ohne nachzufragen, und spielt Klang ab.
    optionen.set_preference("media.navigator.streams.fake", True)
    optionen.set_preference("media.navigator.permission.disabled", True)
    optionen.set_preference("media.autoplay.default", 0)
    browser = webdriver.Firefox(options=optionen)
    fehler = 0
    try:
        for lektion in lektionen:
            notebook = jupytext.read(lektion)
            for zelle in notebook.cells:
                if zelle.cell_type == "code" and not (
                    zelle.source.startswith("%%p5") or zelle.source == "%load_ext p5magic"
                ):
                    fehler += 1
                    print(f"  FEHLER {lektion.name}: unerwartete Codezelle {zelle.source[:40]!r}")
            NotebookClient(notebook, timeout=60, resources={"metadata": {"path": str(KURS)}}).execute()
            arten = {}
            for zelle in notebook.cells:
                arten[zelle.cell_type] = arten.get(zelle.cell_type, 0) + 1
            funde = list(sketches(notebook))
            print(f"{lektion.name}: {arten}, {len(funde)} Sketches")
            for nummer, args, code in funde:
                with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as datei:
                    datei.write(sketch_html(code, args.breite, args.hoehe, args.version, args.mit))
                browser.get(Path(datei.name).as_uri())
                time.sleep(1.5)
                interagieren(browser)
                meldungen = [e.text for e in browser.find_elements(By.CSS_SELECTOR, "#ausgabe .fehler")]
                leinwand = browser.find_elements(By.TAG_NAME, "canvas")
                erwartet_leer = "noCanvas()" in code
                if meldungen or (not leinwand and not erwartet_leer):
                    fehler += 1
                    erste = code.strip().splitlines()[0]
                    print(f"  FEHLER Zelle {nummer} ({erste[:50]}): {meldungen or 'keine Leinwand'}")
    finally:
        browser.quit()
    print(f"Ergebnis: {fehler} Fehler")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
