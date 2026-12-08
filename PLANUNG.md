# Planung: weiterführende Module

Stand: Dezember 2026. Grundlage ist ein Rundgang durch [The Coding Train](https://thecodingtrain.com/), dessen Tracks wir mit dem bisherigen Kurs verglichen haben.

## Wo der Kurs steht

| Coding Train | Kurs | Stand |
|---|---|---|
| *Code! Programming with p5.js* (Variablen bis Arrays) | Lektionen 00–11 | ✅ |
| Side Track *Video Games* | Module 12–15 (Spieleklassiker) | ✅ |
| *The Nature of Code* (Vektoren, Kräfte, Schwingungen, Partikel, Agenten, zelluläre Automaten, Fraktale, genetische Algorithmen, neuronale Netze) | Blöcke A–C | ✅ |
| Side Tracks *Noise*, *Algorithmic Botany*, *Topics in Native JavaScript* | Block B | ✅ |
| Side Tracks *Pixels*, *WebGL*, *Sound*, *p5.js 2.0*, *Working with Data and APIs* | Block D | ⬜ |
| *ml5.js*, *Neural Networks*, *Transformers.js* | vorerst nicht | – |

Wie bisher orientiert sich nur die Themenfolge an den Vorbildern. Texte, Beispiele und Übungen sind eigenständig geschrieben.

## Aufbau jedes Moduls

Wie Lektion 10 und die Spieleklassiker: Lernziele, `%load_ext p5magic`, das Thema in Teile zerlegt, jeder Teil eine eigenständig lauffähige `%%p5`-Zelle mit Erklärung, ein Abschlussprojekt, vier Übungen, eine leere Zelle. Lesebeispiele stehen in ```` ```javascript ````-Blöcken innerhalb von `<!-- #region -->` (siehe `werkzeuge/lesebeispiele.py`).

Die Nummer 16 ist für ein mögliches fünftes Spiel der Spieleklassiker reserviert. Jeder Block beginnt bei einer runden Zahl, damit Platz für Ergänzungen bleibt.

## Block A – Natur simulieren (20–24)

Grundlage für die Blöcke B und C, braucht keine Änderung an `p5magic.py`.

| Nr. | Modul | Inhalt | Abschlussprojekt | Stand |
|---|---|---|---|---|
| 20 | Vektoren | `add`/`sub`/`mult`, `mag`, `normalize`, `setMag`, `limit`, statische Funktionen, Beschleunigung | Verfolger, die der Maus nachjagen | ✅ |
| 21 | Kräfte | Newton (F = m·a), Schwerkraft, Wind, Masse, Reibung, Luftwiderstand, Anziehung | Planetensystem | ✅ |
| 22 | Schwingungen | Winkelgeschwindigkeit, `heading`, Polarkoordinaten, Sinusschwingung, Wellen, Federn | Pendelwelle | ✅ |
| 23 | Partikelsysteme | Lebensdauer, Emitter, Kräfte auf Systeme, Vererbung (`extends`, `super`), Polymorphie | Feuerwerk | ✅ |
| 24 | Autonome Agenten | Suchen, Ankommen, Fliehen, Umherwandern, Flussfelder | Schwarm | ✅ |

## Block B – Emergenz und Algorithmen (30–35)

| Nr. | Modul | Inhalt | Anknüpfung | Abschlussprojekt | Stand |
|---|---|---|---|---|---|
| 30 | Zelluläre Automaten | 1D-Regeln, Game of Life, fallender Sand | 2D-Arrays (Lektion 11) | Fallender Sand | ✅ |
| 31 | Fraktale | rekursive Bäume, Koch-Kurve, L-Systeme | Rekursion (Lektion 11) | Garten aus L-Systemen | ✅ |
| 32 | Generative Kunst mit Rauschen | 2D-Noise, Flussfelder, Noise-Schleifen | `noise` (Lektion 11), Flussfelder (Modul 24) | Generatives Poster | ✅ |
| 33 | Labyrinthe und Wegsuche | Labyrinth erzeugen (Backtracking), Breitensuche, A*-Suche | Raster (Modul 13) | Flucht aus dem Labyrinth | ✅ |
| 34 | Spiel-KI | Tic-Tac-Toe mit Minimax, Alpha-Beta | Rekursion, Spielzustände | Tic-Tac-Toe gegen den Computer | ✅ |
| 35 | Moderne JavaScript-Werkzeuge | `map`/`filter`/`reduce`/`sort`, Spread-Syntax, Destrukturierung | durchgehend | Wetterstation | ✅ |

## Block C – Evolution und Lernen (40–42)

Ohne Zusatzbibliothek, läuft deshalb unverändert in JupyterLite.

| Nr. | Modul | Inhalt | Abschlussprojekt | Stand |
|---|---|---|---|---|
| 40 | Genetische Algorithmen | Fitness, Auswahl, Kreuzung, Mutation; Agenten lernen, ein Ziel zu erreichen | Kluge Raketen | ✅ |
| 41 | Das Perzeptron | Punkte klassifizieren, Lernen sichtbar machen | Perzeptron zum Anfassen | ✅ |
| 42 | Neuronale Netze | mehrschichtiges Netz, XOR-Problem, Training sichtbar, Neuroevolution | Fahrzeuge lernen fahren | ✅ |

## Block D – Medien (50–53)

Braucht vorher technische Arbeit an `p5magic.py` (siehe unten).

| Nr. | Modul | Inhalt |
|---|---|---|
| 50 | Pixel und Bilder | Pixel-Array, Filter, Bildeffekte |
| 51 | 3D mit WebGL | Körper, Licht, Material, Kamera |
| 52 | Klang | Töne erzeugen und analysieren |
| 53 | Daten und `async`/`await` | JSON laden, öffentliche APIs, Laden in p5.js 2 |

## Technische Hürden der Sketch-Umgebung

Einschätzungen anhand von `p5magic.py`, noch nicht getestet:

| Thema | Problem | Mögliche Lösung |
|---|---|---|
| Zusatzbibliotheken (p5.sound, matter.js, ml5.js) | `%%p5` lädt nur p5.js | Option wie `%%p5 400 400 --mit sound` |
| Webcam und Mikrofon | Sandbox-iframe ohne Kamera-/Mikrofon-Freigabe | `allow="camera; microphone"`, Verhalten in JupyterLite prüfen |
| `localStorage` | in der Sandbox ohne `allow-same-origin` gesperrt | vermeiden oder erklären |
| Bilder und Daten laden | nur Quellen mit CORS; Dateien neben dem Notebook sind nicht per URL erreichbar | eigene oder offene Quellen mit CORS |
| Klang starten | Browser erlauben Ton erst nach einer Nutzeraktion | im Modul erklären |

## Reihenfolge

1. Block A (20–24)
2. Block B (30–35), unabhängig von A
3. Block C (40–42)
4. `p5magic.py` erweitern (Bibliotheken, Kamera, Mikrofon), danach Block D
5. ml5.js mit Webcam nur, wenn Punkt 4 zuverlässig in JupyterLite funktioniert

Jeder Block wird ein Pull Request. Jedes Modul wird vor dem Commit als Notebook ausgeführt, und jeder Sketch wird im Browser geprüft.
