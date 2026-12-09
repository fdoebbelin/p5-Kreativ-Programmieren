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

### Spieleklassiker

Acht Module bauen bekannte Spielprinzipien Schritt für Schritt nach, so wie Lektion 10. Namen, Grafik und Level sind eigene Entwürfe. Die Module setzen die Lektionen 00 bis 11 voraus und sind untereinander unabhängig.

| Nr. | Modul | Spielprinzip | Inhalt |
|---|---|---|---|
| 12 | Ballduell | Tennis für zwei an einer Tastatur | `keyIsDown`, Abprallen, Abprallwinkel, Tempo begrenzen |
| 13 | Schlange | Schlange frisst und wächst im Raster | Raster, Vektoren, Array als Warteschlange (`unshift`/`pop`), `frameRate` |
| 14 | Mauerbrecher | Ball räumt eine Mauer ab | verschachtelte Schleifen, Kreis-Rechteck-Kollision, Winkel mit `sin`/`cos`, Spielzustände, HSB-Farben |
| 15 | Felsen im All | Raumschiff zerlegt Felsbrocken | Position, Geschwindigkeit und Beschleunigung als Vektoren, Drehen, Rand-Umbruch, `beginShape`, Zerfall |
| 16 | Flatterflug | Hummel flattert durch Lücken zwischen Säulen | Schwerkraft, Objekte erzeugen und entfernen, Kreis-Rechteck-Kollision, Parallaxe |
| 17 | Minensuche | Minen aus Zahlen erschließen | 2D-Array, Nachbarn zählen, rekursive Flutfüllung, rechte Maustaste, Funktionen als Argument |
| 18 | Blockregen | Fallende Steine zu vollen Reihen legen | Formen als Arrays, erst prüfen, dann bewegen, Drehen per Umbau, `splice`/`unshift`, Zeitsteuerung mit `millis` |
| 19 | Kistenschieber | Roboter schiebt Kisten auf Ziele | Level aus Text, zwei Felder vorausschauen, `every`/`some`, Rückgängig mit Stapel, Kopie und Verweis |

### Natur simulieren

Fünf Module nach dem Vorbild von *The Nature of Code* (Daniel Shiffman, [thecodingtrain.com](https://thecodingtrain.com/)). Sie bauen aufeinander auf und setzen die Lektionen 00 bis 11 voraus. Weitere Blöcke sind in [PLANUNG.md](PLANUNG.md) beschrieben.

| Nr. | Modul | Abschlussprojekt | Inhalt |
|---|---|---|---|
| 20 | Vektoren | Verfolger, die der Maus nachjagen | `add`/`sub`/`mult`, `mag`, `normalize`, `setMag`, `limit`, statische Funktionen, Position–Geschwindigkeit–Beschleunigung |
| 21 | Kräfte | Planetensystem | F = m·a, Schwerkraft, Wind, Masse, Reibung, Luftwiderstand, Anziehung |
| 22 | Schwingungen | Pendelwelle | Winkeltempo, `heading`, Polarkoordinaten, Amplitude und Periode, Wellen, Federn, Pendel |
| 23 | Partikelsysteme | Feuerwerk | Lebensdauer, rückwärts löschen, Emitter, `extends`/`super`, Polymorphie, `blendMode(ADD)` |
| 24 | Autonome Agenten | Schwarm | Steuerkraft, Suchen, Ankommen, Fliehen, Umherwandern, Flussfeld, Abstand/Ausrichtung/Zusammenhalt |

### Emergenz und Algorithmen

Sechs Module zu Algorithmen, die in Spielen, Kunst und Simulationen stecken. Sie setzen die Lektionen 00 bis 11 voraus. Block A ist hilfreich, aber nicht nötig.

| Nr. | Modul | Abschlussprojekt | Inhalt |
|---|---|---|---|
| 30 | Zelluläre Automaten | Fallender Sand | 1D-Regeln (Wolfram-Nummern, Bits), Spiel des Lebens, Torus, Zustände mit Gedächtnis |
| 31 | Fraktale | Garten aus L-Systemen | Rekursion, `randomSeed`, Koch-Kurve, L-Systeme, Schildkrötengrafik mit `push`/`pop` |
| 32 | Generative Kunst mit Rauschen | Generatives Poster | `noiseDetail`, 2D- und 3D-Rauschen, Malen mit Teilchen, Endlosschleifen, `noiseSeed` |
| 33 | Labyrinthe und Wegsuche | Flucht aus dem Labyrinth | Backtracking mit Stapel, Breitensuche mit Warteschlange, Vorgänger, A* |
| 34 | Spiel-KI | Tic-Tac-Toe gegen den Computer | Spielzustand, Gewinnprüfung, Minimax, Tiefe, Alpha-Beta-Beschneidung |
| 35 | Moderne JavaScript-Werkzeuge | Wetterstation | Pfeilfunktionen, `map`/`filter`/`reduce`/`sort`, Spread, Destrukturierung, Vorlagen-Strings |

### Evolution und Lernen

Drei Module über Programme, die selbst eine Lösung finden, statt sie vorgegeben zu bekommen. Sie kommen ohne Zusatzbibliothek aus. Hilfreich sind die Module 21 (Kräfte), 22 (Polarkoordinaten) und 35 (`map`/`reduce`).

| Nr. | Modul | Abschlussprojekt | Inhalt |
|---|---|---|---|
| 40 | Genetische Algorithmen | Kluge Raketen | Suchraum, DNA, Fitness, Auswahl, Kreuzung, Mutation, Auslesedruck |
| 41 | Das Perzeptron | Perzeptron zum Anfassen | gewichtete Summe, überwachtes Lernen, Lernrate, Bias, Grenze bei XOR |
| 42 | Neuronale Netze | Fahrzeuge lernen fahren | versteckte Schicht, Sigmoid, Vorwärtsdurchlauf, Backpropagation, Neuroevolution |

### Medien

Vier Module über Bilder, Raum, Klang und Daten aus dem Netz. Sie nutzen die Optionen `--mit sound`, `--kamera` und `--mikrofon` von `%%p5` (siehe unten) und laden Bilder und Daten aus dem Ordner [`medien`](medien/QUELLEN.md). Eine Internetverbindung ist nötig.

| Nr. | Modul | Abschlussprojekt | Inhalt |
|---|---|---|---|
| 50 | Pixel und Bilder | Fotokabine | Pixel-Array, `loadImage` mit `await`, Filter, eigene Bildeffekte, Mosaik und Rasterdruck, Kamera |
| 51 | 3D mit WebGL | Gleiterflug | Körper, Transformationen im Raum, Licht und Material, `TRIANGLE_STRIP`, Kamera, Texturen |
| 52 | Klang | Schrittsequenzer | Oszillator, Frequenz, Wellenformen, Hüllkurve (ADSR), MIDI-Nummern, FFT, Mikrofon |
| 53 | Daten und `async`/`await` | Erdbebenkarte | JSON, Promises, `try`/`catch`, `Promise.all`, Wetter-Schnittstelle, GeoJSON, Kartenprojektion |

## Direkt im Browser, ohne Installation

Der Kurs steht als [JupyterLite](https://jupyterlite.readthedocs.io/)-Seite auf GitHub Pages bereit:

**[Kurs im Browser öffnen](https://fdoebbelin.github.io/p5-Kreativ-Programmieren/lab/index.html?path=00%20So%20funktioniert%20dieser%20Kurs.ipynb)**

JupyterLab läuft dort vollständig im Browser, Python kommt über Pyodide dazu. Die Lektionen sind dieselben wie hier, nur als `.ipynb`-Notebooks. Hinweise dazu:

- Der erste Start dauert einige Sekunden, weil Python in den Browser geladen wird.
- Eigene Änderungen speichert der Browser lokal. Sie bleiben im selben Browser erhalten, sind aber nicht im Repository und auf anderen Geräten nicht sichtbar. Zum Sichern: Rechtsklick auf die Datei → *Download*.
- Wer eine Lektion auf den Originalzustand zurücksetzen will, löscht sie in der Dateiliste. Danach erscheint wieder die Fassung vom Server.

Die Seite wird bei jedem Push auf `main` von `.github/workflows/jupyterlite.yml` neu gebaut. Lokal bauen und ansehen:

```sh
uv run --group lite python werkzeuge/lite_bauen.py
python -m http.server --directory _site
```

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

- Die Zahlen sind Breite und Höhe des Anzeigebereichs (Standard 400 × 400). Sobald der Sketch läuft, passt sich der Rahmen an Leinwand und Ausgaben an.
- Jeder Sketch läuft in einem eigenen, abgeschotteten iframe, Sketches beeinflussen sich also nicht gegenseitig.
- Ausgaben von `print()` und `console.log()` sowie Fehlermeldungen erscheinen unter der Leinwand.
- Verwendet wird die aktuelle p5.js-Version 2. Mit `%%p5 400 300 --version 1.11` lässt sich eine andere Version wählen.
- `--mit sound` lädt zusätzlich die Bibliothek p5.sound. Statt `sound` geht auch die vollständige https-Adresse einer anderen Bibliothek; mehrere werden durch Kommas getrennt oder mit mehreren `--mit` angegeben.
- `--kamera` und `--mikrofon` erlauben dem Sketch, Kamera (`createCapture`) und Mikrofon (`p5.AudioIn`) anzufragen. Der Browser fragt dann nach der Erlaubnis. Weil Browser Seiten ohne eigenen Ursprung keinen Zugriff auf diese Geräte geben, läuft ein solcher Sketch mit dem Ursprung der Notebook-Seite (`allow-same-origin`). Ohne die Optionen bleibt er davon getrennt. Manche Umgebungen, etwa Editoren mit eingebetteter Notebook-Ansicht, sperren Kamera und Mikrofon ganz.
- `--speichern` erlaubt `storeItem` und `getItem`. So bleibt etwa ein Rekord auch nach dem Neuladen der Seite erhalten. Auch dafür läuft der Sketch mit dem Ursprung der Notebook-Seite, bekommt aber einen eigenen Speicherbereich: Er sieht nur seine eigenen Einträge, und `clearStorage()` löscht auch nur diese. Alle Sketches mit `--speichern` teilen sich diesen Bereich, deshalb lohnen sich eindeutige Namen wie `"rekord-flatterflug"`.
- Mit `save()` oder `saveCanvas()` gespeicherte Bilder landen im Download-Ordner.

Wer ohne Jupyter arbeiten will, kopiert den Inhalt einer `%%p5`-Zelle (ohne die erste Zeile) in den [p5.js-Editor](https://editor.p5js.org/).

## Lektionen prüfen

Das Prüfskript führt jede Lektion als Notebook aus. Dann lädt es jeden Sketch genau so, wie er im Notebook erscheint, als iframe in einem headless Browser. Dort bewegt es die Maus, klickt, drückt Tasten und meldet jeden Fehler, der unter der Leinwand erscheint. Dateien aus `medien/` kommen dabei aus dem Arbeitsordner statt von jsDelivr, und Kamera und Mikrofon liefern ein Testbild und einen Testton.

```sh
uv run --group pruefen playwright install chromium   # einmalig
uv run --group pruefen python werkzeuge/pruefen.py
```

Einzelne Lektionen prüft `werkzeuge/pruefen.py "13 Spieleklassiker Schlange.md"`, Firefox statt Chromium `--browser firefox`. Bilder der fehlerhaften Sketches landen im Ordner `pruefung/`.

Auf GitHub läuft dieselbe Prüfung automatisch bei jedem Pull Request und jedem Push auf `main` (Workflow „Lektionen prüfen“, in Chromium). Geprüft wird nur, was die Änderung betreffen kann (`werkzeuge/auswahl.py`):

- Zentrale Dateien wie `p5magic.py`, das Prüfskript, die Abhängigkeiten oder der Workflow geändert → alle Lektionen.
- Lektion geändert oder neu → nur diese.
- Datei in `medien/` geändert → die Lektionen, die sie laden.
- Sonst, etwa nur README oder PLANUNG → keine Lektion. Der Lauf ist dann nach wenigen Sekunden grün.

Von Hand gestartet (*Run workflow*) prüft er alle Lektionen. Lokal wählt `werkzeuge/pruefen.py --seit origin/main` genauso aus. Fehler erscheinen als Anmerkung an der betroffenen Datei, die Zusammenfassung des Laufs nennt die Auswahl und listet die geprüften Lektionen auf. Hängt ein Sketch länger als zwei Minuten, etwa in einer Endlosschleife, zählt er als Fehler. Firefox läuft dort nicht mit: Ohne Grafikkarte bekommt er headless kein WebGL.

Lesebeispiele, die nicht ausgeführt werden sollen, stehen in ```` ```javascript ````-Blöcken innerhalb von `<!-- #region -->` … `<!-- #endregion -->`. Sonst würde Jupytext daraus eine ausführbare Zelle machen. `werkzeuge/lesebeispiele.py` setzt die Markierungen automatisch.

## Herkunft

Die Themenfolge orientiert sich an Daniel Shiffmans Buch *Learning Processing*. Texte, Beispiele und Übungen dieses Kurses sind eigenständig geschrieben.
