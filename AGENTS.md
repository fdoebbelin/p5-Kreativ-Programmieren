# Hinweise für KI-Agenten

Diese Datei richtet sich an Coding-Agenten (Claude Code, opencode u. a.), die an den Kursunterlagen weiterarbeiten. Was Lernende wissen müssen, steht in [README.md](README.md). Was geplant und erledigt ist, steht in [PLANUNG.md](PLANUNG.md). Vor größeren Arbeiten beide lesen.

## Sitzungen beginnen und beenden

- **Zu Beginn jeder Sitzung [HANDOFF.md](HANDOFF.md) lesen.** Dort stehen der aktuelle Stand, was zuletzt gemacht wurde, und die nächsten Schritte.
- **Am Ende einer Sitzung HANDOFF.md aktualisieren:** Stand mit Datum, was in dieser Sitzung erledigt wurde (PRs, Erkenntnisse) und die nächsten Schritte nach Priorität. Ältere Sitzungen nicht stapeln, die Git-Geschichte reicht. Erledigte nächste Schritte streichen, neue offene Punkte ergänzen. Was dauerhaft geplant ist, gehört in PLANUNG.md.

## Das Projekt in Kürze

- Deutschsprachiger Einsteigerkurs „Kreatives Programmieren mit p5.js“. Die Lektionen sind Markdown-Dateien im Wurzelordner, die Jupytext als Notebook öffnet.
- `p5magic.py` stellt die Zellmagie `%%p5` bereit. Sie rendert jeden Sketch in einem abgeschotteten iframe mit p5.js 2 von jsDelivr.
- Aufbau: Grundkurs 00–11, Spieleklassiker 12–19, Block A „Natur simulieren“ 20–24, Block B „Emergenz und Algorithmen“ 30–35, Block C „Evolution und Lernen“ 40–42, Block D „Medien“ 50–53. Jeder Block beginnt bei einer runden Zahl, damit Platz für Ergänzungen bleibt.
- Die Themenfolge orientiert sich an Shiffmans *Learning Processing*, *The Nature of Code* und den Tracks von The Coding Train. **Texte, Beispiele und Übungen sind immer eigenständig geschrieben.** Nichts übernehmen, nichts eng nachbauen.

## Wichtige Dateien

| Pfad | Zweck |
|---|---|
| `NN Titel.md` | Lektionen und Module (Jupytext-Markdown) |
| `p5magic.py` | `%%p5`-Zellmagie: Argumente, iframe-Sandbox, Ausgabezeile, Speicher-Umleitung |
| `werkzeuge/pruefen.py` | Prüft Aufbau, führt Notebooks aus, lädt jeden Sketch in Playwright |
| `werkzeuge/auswahl.py` | Wählt per `git diff` die Lektionen aus, die eine Änderung betrifft (für CI und `--seit`) |
| `werkzeuge/lesebeispiele.py` | Fasst ```` ```javascript ````-Blöcke in `<!-- #region -->` ein |
| `werkzeuge/lite_bauen.py` | Baut die JupyterLite-Seite nach `_site/` |
| `medien/` + `medien/QUELLEN.md` | Bilder und JSON für Block D, jede Datei mit Urheber und Lizenz |
| `.github/workflows/pruefen.yml` | CI „Lektionen prüfen“ (Chromium) bei jedem PR und Push auf `main`, nur betroffene Lektionen |
| `.github/workflows/jupyterlite.yml` | Baut und veröffentlicht GitHub Pages bei Push auf `main` |
| `lite/jupyter-lite.json` | Einstellungen für JupyterLite |

`*.ipynb`, `_site/`, `_lite_inhalt/`, `pruefung/` und `.pruefseiten/` sind erzeugt und stehen in `.gitignore`. Notebooks nie einchecken. Die Markdown-Datei ist die Quelle.

## Befehle

```sh
uv sync                                                    # Umgebung einrichten
uv run jupyter lab                                         # Kurs lokal öffnen
uv run --group pruefen playwright install chromium         # einmalig
uv run --group pruefen python werkzeuge/pruefen.py         # alle Lektionen prüfen
uv run --group pruefen python werkzeuge/pruefen.py "20 Vektoren.md"   # einzelne Lektion
uv run --group pruefen python werkzeuge/pruefen.py --seit origin/main  # nur betroffene, wie die CI
uv run python werkzeuge/lesebeispiele.py *.md              # Lesebeispiele einfassen
uv run --group lite python werkzeuge/lite_bauen.py         # JupyterLite bauen
```

## Format einer Lektionsdatei

Jede Datei beginnt mit diesem Jupytext-Kopf (unverändert übernehmen):

```yaml
---
jupyter:
  jupytext:
    text_representation:
      extension: .md
      format_name: markdown
  kernelspec:
    display_name: Python 3
    language: python
    name: python3
---
```

Erlaubte Codezellen (das prüft `pruefen.py`):

- genau eine ```` ```python ````-Zelle mit `%load_ext p5magic` direkt nach den Lernzielen
- ```` ```python ````-Zellen, die mit `%%p5 [breite] [hoehe] [optionen]` beginnen

Alles andere ist Text. Lesebeispiele, also Codeausschnitte, die nur gezeigt und nicht ausgeführt werden, stehen als ```` ```javascript ```` innerhalb von `<!-- #region -->` … `<!-- #endregion -->`. Sonst macht Jupytext eine ausführbare Zelle daraus. Nach dem Schreiben `werkzeuge/lesebeispiele.py` laufen lassen.

## Aufbau eines Moduls

Vorbild sind Lektion 10, die Spieleklassiker und die Blöcke A–D:

1. `# NN Titel` (bei Spieleklassikern `# NN Spieleklassiker: Name`) und eine kurze, anschauliche Einleitung
2. `## Lernziele` als Liste mit „Du …“-Sätzen
3. Zelle `%load_ext p5magic`
4. ein Überblick über die Teile (nummerierte Liste)
5. `## Teil 1: …` bis `## Teil N: …`. Jeder Teil erklärt ein Konzept und endet mit **einer eigenständig lauffähigen `%%p5`-Zelle**. Eine Zelle setzt nie Code aus einer anderen voraus, denn jede läuft in ihrem eigenen iframe.
6. ein Abschlussprojekt als letzter Teil, danach kurze Hinweise wie „Drei Dinge lohnen einen genaueren Blick:“
7. `## Übung` mit **vier** nummerierten Übungen, die vierte als „Bonus:“, Tipps inline
8. eine leere `%%p5`-Zelle mit minimalem `setup`/`draw` in der Größe des Abschlussprojekts

## Schreibstil und Code-Konventionen

- **Sprache:** Deutsch, Lernende werden geduzt. Kurze, klare Sätze, Fachbegriffe beim ersten Auftreten **fett** und erklärt. Englische Begriffe nur, wo sie im Code vorkommen. Sonst gibt es deutsche Entsprechungen (z. B. „Versprechen (Promise)“, „Spiel des Lebens“).
- Typografie: deutsche Anführungszeichen „…“, Halbgeviertstrich –, Malzeichen × bei Maßen („400 × 400“), Dezimalkomma im Fließtext.
- **Bezeichner im Code** sind deutsch und ohne Umlaute: `groesse`, `baelle`, `kaestchen`, `ZELLE`. Konstanten in GROSSBUCHSTABEN. p5-eigene Namen bleiben natürlich englisch.
- Kommentare im Code deutsch und sparsam.
- **p5.js 2**: kein `preload()`. Geladen wird in `async function setup()` mit `await loadImage(...)`, `await loadJSON(...)`. Bei Abweichungen von p5.js 1 einen „Früher und heute“-Hinweis geben, wie in Modul 53.
- Spiele und Projekte: **eigene Namen, Grafik und Level**. Bekannte Spielprinzipien sind erlaubt, Nachbauten konkreter Spiele (Name, Figuren, Optik, Level) nicht.
- Querverweise auf frühere Lektionen in Klammern: „(Modul 14)“, „(Lektion 11)“.
- Beschreibungen müssen zum tatsächlichen Verhalten passen. Zahlen wie „nach etwa 20 Generationen“ oder Schwingungsdauern vorher messen oder nachrechnen. Mehrere frühere Korrekturen gingen genau darauf zurück.

## `%%p5`-Optionen

`%%p5 [breite=400] [hoehe=400] [--version X] [--mit sound|URL] [--kamera] [--mikrofon] [--speichern]`

- Breite und Höhe passend zu `createCanvas` wählen. Üblich: 400×300, 400×400, 500×400, 600×400, 600×450.
- `--kamera`, `--mikrofon` und `--speichern` setzen `allow-same-origin`. Nur verwenden, wo es nötig ist.
- `--speichern` leitet `localStorage` auf das Präfix `p5-sketch:` um. Schlüssel eindeutig benennen, z. B. `"rekord-flatterflug"`.
- Neue Optionen in `p5magic.py` auch in der README, im Docstring und, falls die Prüfung sie kennen muss, in `werkzeuge/pruefen.py` nachtragen.

## Medien und externe Daten

- Eigene Dateien kommen nach `medien/` und werden über jsDelivr geladen: `https://cdn.jsdelivr.net/gh/fdoebbelin/p5-Kreativ-Programmieren@main/medien/<datei>`. Die Prüfung liefert sie aus dem Arbeitsordner, neue Medien eines PRs funktionieren dort also schon vor dem Merge.
- Nur frei lizenzierte Medien (CC0, gemeinfrei). Jede Datei mit Urheber und Lizenz in `medien/QUELLEN.md` eintragen. Bilder klein halten (z. B. 450 × 300).
- Externe Schnittstellen nur mit CORS-Freigabe und ohne Schlüssel (bisher Open-Meteo, USGS). Fehler mit `try`/`catch` abfangen.

## Prüfen vor dem Commit

1. `werkzeuge/lesebeispiele.py` auf geänderte Dateien anwenden
2. `werkzeuge/pruefen.py` für die geänderten Lektionen laufen lassen. Alle Sketches müssen fehlerfrei sein. Bilder fehlerhafter Sketches landen in `pruefung/`.
3. Bei Änderungen an `p5magic.py` den ganzen Kurs prüfen
4. Wo möglich, Sketches auch interaktiv ausprobieren: Spielbarkeit, Tempo, ob die Beschreibung stimmt

Die Prüfung kann Fehler finden, aber nicht beurteilen, ob ein Sketch didaktisch funktioniert. Ein Sketch läuft höchstens 120 s, bevor er als hängend gilt.

## Dokumentation aktuell halten

Bei neuen oder geänderten Modulen immer mitpflegen:

- **README.md:** Tabelle des Blocks (Nr., Modul, Abschlussprojekt bzw. Spielprinzip, Inhalt), ggf. die Einleitung des Blocks
- **PLANUNG.md:** Status ✅, „Wo der Kurs steht“, offene Punkte, Reihenfolge
- **medien/QUELLEN.md** bei neuen Medien

## Git-Arbeitsweise

- Die CI prüft nur betroffene Lektionen: zentrale Dateien (`p5magic.py`, `werkzeuge/pruefen.py`, `werkzeuge/auswahl.py`, `pyproject.toml`, `uv.lock`, Workflow) → alle, geänderte Lektionen → diese, geänderte Medien → die Lektionen, die sie laden, sonst keine. Kommt eine neue zentrale Datei hinzu, in `ZENTRAL` in `werkzeuge/auswahl.py` eintragen.
- Nicht direkt auf `main` arbeiten. Für jeden Block bzw. jede zusammenhängende Änderung einen eigenen Branch und Pull Request anlegen. Die CI „Lektionen prüfen“ muss grün sein.
- Commit-Nachrichten deutsch, kurz, im Muster `Bereich: was` – z. B. `Block D: Modul 52 Klang`, `p5magic: …`, `Prüfung: …`, `Fraktale: Pflanzen im L-System-Garten größer zeichnen`.
- Committen und Pushen nur nach Rückfrage oder auf ausdrücklichen Auftrag.

## Offene Punkte (Stand Dezember 2026)

- ml5.js mit Webcam ist technisch möglich (`--mit <URL> --kamera`), inhaltlich aber noch nicht geplant.
- Firefox in der CI ist zurückgestellt (kein WebGL headless ohne GPU).
