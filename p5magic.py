"""Zellmagie %%p5 für Jupyter: zeigt einen p5.js-Sketch als Live-Leinwand an.

Laden im Notebook mit ``%load_ext p5magic``, danach in einer Zelle::

    %%p5 400 300
    function setup() {
      createCanvas(400, 300);
    }

Die Zahlen sind Breite und Höhe des Anzeigebereichs (Standard 400 x 400).
Der Sketch läuft in einem abgeschotteten iframe. Ausgaben von ``print()``
und ``console.log()`` sowie Fehlermeldungen erscheinen unter der Leinwand.
Sobald der Sketch läuft, passt sich der Rahmen an Leinwand und Ausgaben an.

Zusatzbibliotheken lädt die Option ``--mit``, etwa ``%%p5 400 300 --mit sound``
für p5.sound. Statt eines Namens aus ``BIBLIOTHEKEN`` geht auch eine
vollständige https-Adresse. ``--kamera`` und ``--mikrofon`` erlauben dem
Sketch, Kamera (``createCapture``) und Mikrofon (``p5.AudioIn``) anzufragen;
der Browser fragt dann wie gewohnt nach der Erlaubnis. Bilder speichern
(``save``) geht immer.
"""

import argparse
import html
import json
import shlex

from IPython.core.error import UsageError
from IPython.core.magic import Magics, cell_magic, magics_class
from IPython.display import display

P5_VERSION = "2"
AUSGABE_HOEHE = 90

# Kurznamen für --mit. Jede Bibliothek wird nach p5.js geladen.
BIBLIOTHEKEN = {
    "sound": "https://cdn.jsdelivr.net/npm/p5.sound@0.4/dist/p5.sound.min.js",
}

# Was der Sketch im iframe darf: Skripte ausführen und Dateien speichern.
SANDBOX = "allow-scripts allow-downloads"
# Kamera und Mikrofon verweigert der Browser Seiten ohne eigenen Ursprung.
# Nur mit --kamera oder --mikrofon bekommt der Sketch deshalb den Ursprung
# der Notebook-Seite (allow-same-origin) und die passende Freigabe. Ohne
# diese Optionen bleibt er von der Notebook-Seite getrennt.
GERAETE = {"kamera": "camera", "mikrofon": "microphone"}

_RAHMEN = """<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<style>
  body {{ margin: 0; display: flex; flex-direction: column; font-family: sans-serif; }}
  canvas {{ display: block; }}
  #ausgabe {{ order: 99; margin: 4px 0 0; padding: 4px 6px; max-height: {ausgabe}px;
             overflow-y: auto; font: 12px/1.4 monospace; background: #f4f4f4;
             white-space: pre-wrap; }}
  #ausgabe:empty {{ display: none; }}
  .fehler {{ color: #b00020; }}
</style>
<script>
(function () {{
  const zuText = (wert) => {{
    if (typeof wert === "string") return wert;
    if (wert instanceof Error || (wert && wert.name && wert.message)) return erklaere(wert);
    try {{ return JSON.stringify(wert); }} catch (e) {{ return String(wert); }}
  }};
  // Kamera und Mikrofon scheitern oft an der Umgebung, nicht am Sketch.
  function erklaere(fehler) {{
    if (fehler.name === "NotAllowedError")
      return "Kein Zugriff auf Kamera oder Mikrofon. Erlaube den Zugriff im Browser; " +
        "manche Umgebungen (etwa Editoren mit eingebetteten Notebooks) sperren ihn ganz.";
    if (fehler.name === "NotFoundError")
      return "Keine Kamera oder kein Mikrofon gefunden.";
    return fehler.name && fehler.name !== "Error" ? fehler.name + ": " + fehler.message : fehler.message;
  }}
  // Meldungen, bevor die Ausgabezeile existiert (etwa beim Laden einer
  // Bibliothek), warten, bis die Seite fertig aufgebaut ist.
  const wartend = [];
  function schreibe(text, fehler) {{
    const ziel = document.getElementById("ausgabe");
    if (!ziel) {{ wartend.push([text, fehler]); return; }}
    const zeile = document.createElement("div");
    if (fehler) zeile.className = "fehler";
    zeile.textContent = text;
    ziel.appendChild(zeile);
    ziel.scrollTop = ziel.scrollHeight;
  }}
  // "%c" färbt Konsolentext mit CSS ein; unter der Leinwand fallen Marke und
  // Stilangabe weg.
  const ohneStil = (werte) => {{
    if (typeof werte[0] !== "string" || !werte[0].includes("%c")) return werte;
    const anzahl = werte[0].split("%c").length - 1;
    return [werte[0].replaceAll("%c", ""), ...werte.slice(1 + anzahl)];
  }};
  const original = console.log.bind(console);
  console.log = (...werte) => {{ original(...werte); schreibe(ohneStil(werte).map(zuText).join(" "), false); }};
  // p5.sound baut auf Tone.js auf, das sich sonst in jedem Sketch vorstellt.
  window.TONE_SILENCE_LOGGING = true;
  const fehler = console.error.bind(console);
  console.error = (...werte) => {{ fehler(...werte); schreibe("Fehler: " + werte.map(zuText).join(" "), true); }};
  // p5.js 2 verschluckt Fehler aus setup(). Deshalb werden die Funktionen
  // des Sketches nach dem Laden umhüllt und melden ihre Fehler selbst.
  function melde(fehler) {{
    if (fehler && typeof fehler === "object") {{
      if (fehler.__gemeldet) return;
      fehler.__gemeldet = true;
    }}
    schreibe("Fehler: " + (fehler && fehler.message ? erklaere(fehler) : zuText(fehler)), true);
  }}
  window.__p5melde = melde;
  window.__p5umhuelle = function () {{
    const namen = ["setup", "draw", "mousePressed", "mouseReleased", "mouseClicked",
      "mouseMoved", "mouseDragged", "doubleClicked", "mouseWheel", "keyPressed",
      "keyReleased", "keyTyped", "windowResized"];
    for (const name of namen) {{
      const fn = window[name];
      if (typeof fn !== "function") continue;
      window[name] = function (...args) {{
        try {{
          const ergebnis = fn.apply(this, args);
          if (ergebnis && typeof ergebnis.then === "function") return ergebnis.catch(melde);
          return ergebnis;
        }} catch (e) {{
          melde(e);
          if (typeof noLoop === "function") noLoop();
        }}
      }};
    }}
  }};
  window.addEventListener("error", (e) => {{
    if (e.error && e.error.__gemeldet) return;
    melde(e.error || e.message);
  }});
  window.addEventListener("unhandledrejection", (e) => melde(e.reason));
  window.addEventListener("DOMContentLoaded", () => {{
    for (const [text, fehler] of wartend.splice(0)) schreibe(text, fehler);
    if (typeof p5 === "undefined")
      schreibe("Fehler: p5.js konnte nicht geladen werden (keine Internetverbindung?)", true);
  }});
}})();
</script>
<script src="https://cdn.jsdelivr.net/npm/p5@{version}/lib/p5.min.js"></script>
{bibliotheken}</head>
<body>
<pre id="ausgabe"></pre>
<script>
{code}
</script>
<script>window.__p5umhuelle();</script>
<script>
// Meldet der Notebook-Seite, wie groß Leinwand und Ausgaben tatsächlich sind,
// damit der Rahmen genau passt (siehe _ANPASSEN).
(function () {{
  let zuletzt = "";
  function melde() {{
    const leinwand = document.querySelector("canvas");
    const groesse = {{
      p5rahmen: true,
      breite: leinwand ? Math.ceil(leinwand.getBoundingClientRect().width) : null,
      hoehe: Math.ceil(document.body.getBoundingClientRect().height),
    }};
    const text = JSON.stringify(groesse);
    if (text === zuletzt) return;
    zuletzt = text;
    parent.postMessage(groesse, "*");
  }}
  new ResizeObserver(melde).observe(document.body);
  new MutationObserver(melde).observe(document.body, {{ childList: true, subtree: true }});
}})();
</script>
</body>
</html>
"""


# Läuft in der Notebook-Seite und setzt die Größe jedes Sketch-Rahmens auf
# die Werte, die der Sketch meldet. Ohne dieses Skript (etwa in einer
# Umgebung, die Skripte in Ausgaben nicht ausführt) bleibt der Rahmen so groß,
# wie %%p5 ihn anlegt.
_ANPASSEN = """<script>
(function () {
  if (window.__p5rahmen) return;
  window.__p5rahmen = true;
  window.addEventListener("message", (e) => {
    const d = e.data;
    if (!d || d.p5rahmen !== true) return;
    for (const rahmen of document.querySelectorAll("iframe.p5-sketch")) {
      if (rahmen.contentWindow !== e.source) continue;
      if (d.breite) rahmen.style.width = d.breite + "px";
      rahmen.style.height = d.hoehe + "px";
    }
  });
})();
</script>"""


def bibliothek_url(name):
    """Löst einen Kurznamen aus BIBLIOTHEKEN oder eine https-Adresse auf."""
    if name in BIBLIOTHEKEN:
        return BIBLIOTHEKEN[name]
    if name.startswith(("https://", "http://")):
        return name
    bekannt = ", ".join(sorted(BIBLIOTHEKEN))
    raise UsageError(
        f"Unbekannte Bibliothek {name!r}. Bekannt sind: {bekannt}. "
        "Andere Bibliotheken gibst du mit ihrer vollständigen https-Adresse an."
    )


def _skript_tags(bibliotheken):
    tags = []
    for name in bibliotheken:
        url = html.escape(bibliothek_url(name), quote=True)
        meldung = json.dumps(f"Die Bibliothek {name} konnte nicht geladen werden.")
        tags.append(
            f'<script src="{url}" onerror="__p5melde({html.escape(meldung, quote=True)})"></script>\n'
        )
    return "".join(tags)


def sketch_html(code, breite=400, hoehe=400, version=P5_VERSION, bibliotheken=()):
    """Baut die vollständige HTML-Seite für einen Sketch."""
    sicher = code.replace("</script", "<\\/script")
    return _RAHMEN.format(
        version=version,
        ausgabe=AUSGABE_HOEHE,
        code=sicher,
        bibliotheken=_skript_tags(bibliotheken),
    )


def sketch_iframe(code, breite=400, hoehe=400, version=P5_VERSION, bibliotheken=(), geraete=()):
    """Bettet die Sketch-Seite als iframe ein, wie sie im Notebook erscheint.

    ``geraete`` enthält "kamera" und/oder "mikrofon".
    """
    seite = html.escape(sketch_html(code, breite, hoehe, version, bibliotheken), quote=True)
    sandbox, freigabe = SANDBOX, ""
    if geraete:
        sandbox += " allow-same-origin"
        freigabe = f'allow="{"; ".join(GERAETE[g] for g in geraete)}" '
    return (
        f'<iframe class="p5-sketch" srcdoc="{seite}" width="{breite + 4}" '
        f'height="{hoehe + AUSGABE_HOEHE + 16}" sandbox="{sandbox}" {freigabe}'
        'style="border: 1px solid #ccc; display: block;"></iframe>'
        + _ANPASSEN
    )


def _argumente(zeile):
    parser = argparse.ArgumentParser(prog="%%p5", add_help=False)
    parser.add_argument("breite", nargs="?", type=int, default=400)
    parser.add_argument("hoehe", nargs="?", type=int, default=400)
    parser.add_argument("--version", default=P5_VERSION)
    parser.add_argument("--mit", action="append", default=[])
    parser.add_argument("--kamera", action="store_true")
    parser.add_argument("--mikrofon", action="store_true")
    args = parser.parse_args(shlex.split(zeile))
    # --mit sound,https://… und --mit sound --mit https://… sind gleichwertig.
    args.mit = [teil.strip() for wert in args.mit for teil in wert.split(",") if teil.strip()]
    args.geraete = [g for g in GERAETE if getattr(args, g)]
    return args


@magics_class
class P5Magics(Magics):
    @cell_magic
    def p5(self, zeile, zelle):
        """%%p5 [breite] [hoehe] [--version X] [--mit sound] [--kamera] [--mikrofon]

        Zeigt den Sketch als Leinwand an.
        """
        args = _argumente(zeile)
        # Als rohes text/html ausgeben: IPython.display.HTML warnt bei jedem
        # Inhalt, der mit <iframe beginnt ("Consider using IFrame instead").
        # IFrame passt nicht, weil der Sketch als srcdoc im Sandbox-iframe läuft.
        iframe = sketch_iframe(
            zelle, args.breite, args.hoehe, args.version, args.mit, args.geraete
        )
        display({"text/html": iframe}, raw=True)


def load_ipython_extension(ipython):
    ipython.register_magics(P5Magics)
