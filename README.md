# Kreatives Programmieren mit p5.js

Ein Einsteigerkurs ins Programmieren mit JavaScript und [p5.js](https://p5js.org/). Statt mit Zahlenkolonnen beginnt jede Lektion mit etwas Sichtbarem: Formen, Farben, Bewegung, am Ende ein kleines Spiel. Jede Codezeile hat ein Ergebnis auf der Leinwand.

Die Lektionen sind Markdown-Dateien, die JupyterLab direkt als Notebook öffnet. Jeder Sketch läuft live in seiner Zelle – ohne Webserver, ohne Kopieren in einen Online-Editor.

## Lektionen

| Nr. | Lektion | Inhalt |
|---|---|---|
| 00 | So funktioniert dieser Kurs | Notebook bedienen, erster Sketch, Ausgaben und Fehler |
| 01 | Zeichnen auf der Leinwand | Koordinaten, Grundformen, Farben |
| 02 | Bewegung mit setup und draw | Bildschleife, Maus, Klicks und Tasten |
| 03 | Verschieben und Drehen | `translate`, `rotate`, `push` und `pop` |
| 04 | Variablen | `let` und `const`, Systemvariablen, Objekte, `map`, `random` |
| 05 | Bedingungen | `if`/`else`, logische Verknüpfungen, springender Ball |
| 06 | Schleifen | `while`, `for`, Gültigkeitsbereich, Raster |
| 07 | Funktionen | Parameter, Rückgabewerte, Zerlegen |
| 08 | Objekte und Klassen | `class`, `constructor`, Methoden, `new` |
| 09 | Arrays | Index, `push`/`splice`, viele Objekte |
| 10 | Ein Spiel bauen | Schrittweise Entwicklung, Fehlersuche |
| 11 | Mathematik für Bewegung | Modulo, Wahrscheinlichkeit, `noise`, `sin`/`cos`, Rekursion, 2D-Arrays |

Jede Lektion endet mit Übungen und einer leeren Zelle zum Ausprobieren.

## Einrichtung

Voraussetzung ist [uv](https://docs.astral.sh/uv/). Die Sketches laden p5.js aus dem Netz (jsDelivr), eine Internetverbindung ist also nötig.

```sh
uv sync
uv run jupytext-config --settings-file .venv/etc/jupyter/labconfig/default_setting_overrides.json set-default-viewer markdown
uv run jupyter lab
```

Die zweite Zeile sorgt dafür, dass JupyterLab Markdown-Dateien per Doppelklick als Notebook öffnet. Die Einstellung liegt nur in der `.venv` dieses Kurses und verändert keine anderen Jupyter-Installationen. Ohne sie geht es auch: Rechtsklick auf die Datei → *Öffnen mit* → *Jupytext Notebook*.

Änderungen im Notebook speichert Jupytext zurück in die Markdown-Datei.

## Wie die Sketches im Notebook laufen

Die Datei `p5magic.py` stellt die Zellmagie `%%p5` bereit. Jede Lektion lädt sie in ihrer ersten Codezelle:

```python
%load_ext p5magic
```

Danach wird der JavaScript-Code jeder `%%p5`-Zelle als p5.js-Sketch angezeigt:

```python
%%p5 400 300
function setup() {
  createCanvas(400, 300);
}
function draw() {
  background(220);
  circle(mouseX, mouseY, 40);
}
```

- Die Zahlen sind Breite und Höhe des Anzeigebereichs (Standard 400 × 400).
- Jeder Sketch läuft in einem eigenen, abgeschotteten iframe, Sketches beeinflussen sich also nicht gegenseitig.
- Ausgaben von `print()` und `console.log()` sowie Fehlermeldungen erscheinen unter der Leinwand.
- Verwendet wird die aktuelle p5.js-Version 2. Mit `%%p5 400 300 --version 1.11` lässt sich eine andere Version wählen.

Wer ohne Jupyter arbeiten will, kopiert den Inhalt einer `%%p5`-Zelle (ohne die erste Zeile) in den [p5.js-Editor](https://editor.p5js.org/).

## Lektionen prüfen

Das Prüfskript führt jede Lektion als Notebook aus, lädt alle Sketches in einem headless Firefox, bewegt die Maus, klickt, drückt Tasten und meldet jeden Fehler:

```sh
uv run --group pruefen python werkzeuge/pruefen.py
```

Lesebeispiele, die nicht ausgeführt werden sollen, stehen in ```` ```javascript ````-Blöcken innerhalb von `<!-- #region -->` … `<!-- #endregion -->`. Sonst würde Jupytext daraus eine ausführbare Zelle machen. `werkzeuge/lesebeispiele.py` setzt die Markierungen automatisch.

## Herkunft

Die Themenfolge orientiert sich an Daniel Shiffmans Buch *Learning Processing*. Texte, Beispiele und Übungen dieses Kurses sind eigenständig geschrieben.
