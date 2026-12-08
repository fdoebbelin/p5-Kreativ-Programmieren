# Planung: weiterführende Module

Stand: Dezember 2026. Grundlage ist ein Rundgang durch [The Coding Train](https://thecodingtrain.com/), dessen Tracks wir mit dem bisherigen Kurs verglichen haben.

## Wo der Kurs steht

| Coding Train | Kurs | Stand |
|---|---|---|
| *Code! Programming with p5.js* (Variablen bis Arrays) | Lektionen 00–11 | ✅ |
| Side Track *Video Games* | Module 12–19 (Spieleklassiker) | ✅ |
| *The Nature of Code* (Vektoren, Kräfte, Schwingungen, Partikel, Agenten, zelluläre Automaten, Fraktale, genetische Algorithmen, neuronale Netze) | Blöcke A–C | ✅ |
| Side Tracks *Noise*, *Algorithmic Botany*, *Topics in Native JavaScript* | Block B | ✅ |
| Side Tracks *Pixels*, *WebGL*, *Sound*, *p5.js 2.0*, *Working with Data and APIs* | Block D | ✅ |
| *ml5.js* (Beginner's Guide to Machine Learning) | Block E (60–64) | geplant |
| *Transformers.js* | vorerst nicht | – |

Wie bisher orientiert sich nur die Themenfolge an den Vorbildern. Texte, Beispiele und Übungen sind eigenständig geschrieben.

## Aufbau jedes Moduls

Wie Lektion 10 und die Spieleklassiker: Lernziele, `%load_ext p5magic`, das Thema in Teile zerlegt, jeder Teil eine eigenständig lauffähige `%%p5`-Zelle mit Erklärung, ein Abschlussprojekt, vier Übungen, eine leere Zelle. Lesebeispiele stehen in ```` ```javascript ````-Blöcken innerhalb von `<!-- #region -->` (siehe `werkzeuge/lesebeispiele.py`).

Die Spieleklassiker belegen die Nummern 12 bis 19. Jeder Block beginnt bei einer runden Zahl, damit Platz für Ergänzungen bleibt.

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

Nutzt die Erweiterungen von `p5magic.py` (siehe unten). Bilder und Daten liegen im Ordner `medien` und werden über jsDelivr aus dem Repository geladen.

| Nr. | Modul | Inhalt | Abschlussprojekt | Stand |
|---|---|---|---|---|
| 50 | Pixel und Bilder | Pixel-Array, `loadImage` mit `await`, Filter, eigene Bildeffekte, Kamera | Fotokabine | ✅ |
| 51 | 3D mit WebGL | Körper, Licht, Material, eigene Formen, Kamera, Texturen | Gleiterflug | ✅ |
| 52 | Klang | Oszillator, Hüllkurve, Tonleiter, FFT, Mikrofon (p5.sound) | Schrittsequenzer | ✅ |
| 53 | Daten und `async`/`await` | JSON, Promises, Fehlerbehandlung, Open-Meteo, USGS-Erdbeben | Erdbebenkarte | ✅ |

## Block E – Maschinelles Lernen mit ml5.js (60–64)

Entwurf, noch nicht freigegeben. Baut auf Block C auf: Dort haben die Lernenden Perzeptron und neuronales Netz selbst programmiert, hier benutzen sie fertig trainierte Modelle und trainieren eigene mit ml5.js.

| Nr. | Modul | Inhalt | Anknüpfung | Abschlussprojekt |
|---|---|---|---|---|
| 60 | Maschinelles Lernen im Browser | Was ein trainiertes Modell ist, Modell laden mit `await`, Klassifizieren, Wahrscheinlichkeiten als Balken, Grenzen und Fehler, Datenschutz | `async`/`await` (Modul 53), Klassifizieren (Modul 41) | Kritzelraten: Der Computer rät, was man zeichnet (DoodleNet) |
| 61 | Hände erkennen | `handPose`, 21 Punkte mit Namen, Video spiegeln, mehrere Hände, Abstände als Geste (Daumen und Zeigefinger zusammen), Glätten mit `lerp` | Vektoren und `dist` (Modul 20) | Luftmalerei: mit zusammengedrückten Fingern in die Luft zeichnen |
| 62 | Gesicht und Körper | `faceMesh` (468 Punkte, Mund, Augen), `bodyPose` (33 Punkte, Skelett aus Verbindungen), Haltungen erkennen | Zustände (Spieleklassiker) | Hampelmann-Zähler mit Zustandsautomat |
| 63 | Eigene Modelle trainieren | `neuralNetwork`: Daten sammeln, normalisieren, trainieren, Verlust als Kurve, klassifizieren und Regression | Netz von Hand (Modul 42) | Farbenlehrer: Das Netz lernt aus Beispielen, Farben zu benennen |
| 64 | Gesten lernen | Handpunkte als Trainingsdaten, relativ zum Handgelenk, Daten sammeln per Taste, speichern, live erkennen | Module 61 und 63, `--speichern` | Schere, Stein, Papier gegen den Computer |

Jedes Modul beginnt mit Standbildern statt der Webcam. So läuft der Einstieg auch ohne Kamera, und die automatische Prüfung sieht echte Treffer. Die Webcam kommt erst in den späteren Teilen dazu. Jede Übung 4 ist wie gewohnt ein Bonus, etwa Flatterflug mit Armschlägen steuern (62) oder eigene Gesten (64).

Nicht in Block E: MobileNet, MoveNet, Geräuscherkennung, Stimmungsanalyse und Teachable Machine laden ihre Modelle von Google-Servern (tfhub.dev, storage.googleapis.com), Tiefenschätzung und Spracherkennung von Hugging Face. Block E nutzt nur Modelle, die über jsDelivr kommen, also über denselben Dienst wie p5.js selbst. Ob einzelne dieser Modelle später als Ergänzung kommen, entscheiden wir nach Block E.

### Technik (geprüft im Dezember 2026, ml5.js 1.5.1 mit p5.js 2.4, Chromium)

| Thema | Befund | Plan |
|---|---|---|
| ml5 im `srcdoc`-iframe | Bricht schon beim Laden ab („Invalid base URL“): Die eingebaute ONNX-Laufzeit baut aus `location.origin` eine Adresse, und die ist bei `about:srcdoc` „null“. `<base href>` hilft nicht | Zellen mit `--mit ml5` laden die Sketch-Seite über eine Blob-Adresse statt `srcdoc`; damit läuft ml5 |
| `localStorage` | ml5 liest `localStorage` beim Laden, ohne `allow-same-origin` Abbruch mit SecurityError | `--mit ml5` setzt `allow-same-origin` und dieselbe Umlenkung wie `--speichern` |
| Modelle | `handPose`, `faceMesh`, `bodyPose("BlazePose")` mit `runtime: "mediapipe"` und `DoodleNet` laden von jsDelivr; `neuralNetwork` braucht keinen Download. Standardmodelle (MoveNet, MobileNet) kommen von tfhub.dev | im Kurs immer `runtime: "mediapipe"` angeben; geprüft: Treffer an Testbildern aus `tensorflow/tfjs-models` (Hände, Körper, Gesicht), DoodleNet erkennt einen gezeichneten Kreis, `neuralNetwork` lernt XOR |
| `bodySegmentation` | `SelfieSegmentation` scheitert im Test mit einem Tensor-Fehler | nicht verwenden |
| Begrüßung | ml5 schreibt bei jedem Laden ein mehrzeiliges Banner in die Ausgabe | wie beim Tone.js-Banner herausfiltern |
| Größe | `ml5.min.js` hat 4,9 MB, die Modelle zusammen einige MB; der Browser speichert beides zwischen | Ladeanzeige im Sketch, bis das Modell bereit ist |
| Testbilder | Fotos von Händen, Körpern und Gesichtern | entweder die Testbilder aus `tensorflow/tfjs-models` (Apache-2.0) über jsDelivr oder eigene Fotos im Ordner `medien` |
| Prüfung in CI | Die simulierte Kamera zeigt ein Testbild ohne Menschen | Webcam-Sketches müssen ohne Treffer fehlerfrei laufen; die Treffer prüfen die Standbild-Teile |

Datenschutz: Alle Modelle laufen im Browser. Kamerabilder verlassen den Rechner nicht, geladen werden nur die Modelldateien. Das gehört in Modul 60, zusammen mit der Frage, mit wessen Daten ein Modell trainiert wurde und wo es danebenliegt.

## Technische Hürden der Sketch-Umgebung

Gelöst für Block D, geprüft in Chromium (direkt, als eingebettetes iframe und in JupyterLite):

| Thema | Problem | Lösung |
|---|---|---|
| Zusatzbibliotheken | `%%p5` lud nur p5.js | `--mit sound` lädt p5.sound 0.4 (auf Tone.js aufgebaut, für p5.js 2); auch beliebige https-Adressen |
| Webcam und Mikrofon | `getUserMedia` verweigert Seiten ohne eigenen Ursprung („Invalid security origin“), eine `allow`-Freigabe allein reicht nicht | `--kamera` / `--mikrofon` setzen `allow-same-origin` und `allow="camera"` bzw. `"microphone"`, nur für diese Zelle |
| Bilder speichern | `save()` in der Sandbox blockiert | `allow-downloads` immer gesetzt |
| `localStorage` | in der Sandbox ohne `allow-same-origin` gesperrt | `--speichern` setzt `allow-same-origin` und lenkt `localStorage` auf einen eigenen Bereich (Präfix `p5-sketch:`), damit der Sketch die Einträge der Notebook-Seite weder sieht noch löscht; genutzt in den Übungen der Module 16, 17 und 19 |
| Bilder und Daten laden | nur Quellen mit CORS; Dateien neben dem Notebook sind nicht per URL erreichbar | eigene Dateien über jsDelivr (`cdn.jsdelivr.net/gh/…@main/medien/…`), öffentliche Schnittstellen mit CORS (Open-Meteo, USGS) |
| Klang starten | Browser erlauben Ton erst nach einer Nutzeraktion | im Modul erklärt, Sketches starten Ton beim ersten Klick |
| Fehler aus Bibliotheken | Meldungen vor dem Aufbau der Ausgabezeile gingen verloren, Tone.js schrieb ein Banner in jede Ausgabe | Meldungen werden gepuffert, `%c`-Formatierung entfernt, `TONE_SILENCE_LOGGING` gesetzt |

Noch offen: Open-Meteo und USGS ließen sich aus der Entwicklungsumgebung nicht erreichen. Die Module 53 Teil 4–6 sind gegen nachgebaute Antworten im dokumentierten Format getestet und sollten nach dem Veröffentlichen einmal mit echten Daten ausprobiert werden.

## Reihenfolge

1. Block A (20–24)
2. Block B (30–35), unabhängig von A
3. Block C (40–42)
4. `p5magic.py` erweitern (Bibliotheken, Kamera, Mikrofon), danach Block D
5. `p5magic.py` für ml5 erweitern (`--mit ml5`, Blob-Adresse, Banner filtern), danach Block E (60–64)

Jeder Block wird ein Pull Request. Jedes Modul wird vor dem Commit als Notebook ausgeführt, und jeder Sketch wird im Browser geprüft. Seit Dezember 2026 übernimmt das der Workflow „Lektionen prüfen“ (`werkzeuge/pruefen.py`) bei jedem Pull Request automatisch, in Chromium. Firefox wurde versucht und zurückgestellt: Headless ohne Grafikkarte bekommt er kein WebGL, und mit Fenster auf einem virtuellen Bildschirm bremst er die parallel geprüften Seiten so stark aus, dass fast alle Sketches in die Zeitüberschreitung laufen.
