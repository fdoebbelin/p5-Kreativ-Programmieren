"""Wählt die Lektionen aus, die nach einer Änderung geprüft werden müssen.

Aufruf aus dem Kursordner:

    python werkzeuge/auswahl.py [REF]

Verglichen wird der aktuelle Stand mit dem gemeinsamen Vorgänger von REF
(``git diff REF...HEAD``). Ausgegeben wird eine Lektion pro Zeile, die
Begründung landet auf stderr und, in GitHub Actions, in der Zusammenfassung.

- Zentrale Dateien geändert (``p5magic.py``, Prüfskript, Abhängigkeiten,
  Workflow) → alle Lektionen.
- Lektion geändert oder neu → diese Lektion.
- Datei in ``medien/`` geändert → alle Lektionen, die sie laden.
- Sonst (etwa nur README, PLANUNG, AGENTS.md) → keine.

Ohne REF, oder wenn REF unbekannt ist, werden alle Lektionen ausgewählt.
Braucht nur die Standardbibliothek und git.
"""

import os
import subprocess
import sys
from pathlib import Path

KURS = Path(__file__).resolve().parent.parent
MUSTER = "[0-9][0-9] *.md"

# Änderungen an diesen Dateien können jede Lektion betreffen.
ZENTRAL = {
    "p5magic.py",
    "werkzeuge/pruefen.py",
    "werkzeuge/auswahl.py",
    "pyproject.toml",
    "uv.lock",
    ".github/workflows/pruefen.yml",
}


def alle():
    return sorted(KURS.glob(MUSTER))


def geaenderte_dateien(ref):
    """Geänderte Pfade seit dem gemeinsamen Vorgänger von ref, None bei Fehler."""
    if not ref or set(ref) == {"0"}:
        return None
    ergebnis = subprocess.run(
        ["git", "diff", "--name-only", "--no-renames", f"{ref}...HEAD"],
        cwd=KURS, capture_output=True, text=True,
    )
    if ergebnis.returncode != 0:
        print(ergebnis.stderr.strip(), file=sys.stderr)
        return None
    return [z for z in ergebnis.stdout.splitlines() if z]


def auswaehlen(ref):
    """Gibt (Lektionen, Begründung) zurück."""
    dateien = geaenderte_dateien(ref)
    if dateien is None:
        return alle(), f"kein Vergleich mit „{ref or '–'}“ möglich, deshalb alle Lektionen"

    zentral = sorted(ZENTRAL.intersection(dateien))
    if zentral:
        return alle(), "zentrale Dateien geändert (" + ", ".join(zentral) + "), deshalb alle Lektionen"

    auswahl = set()
    gruende = []
    for pfad in dateien:
        datei = KURS / pfad
        if "/" not in pfad and datei.match(MUSTER) and datei.exists():
            auswahl.add(datei)
            gruende.append(f"{pfad} geändert")
        elif pfad.startswith("medien/"):
            nutzer = [l for l in alle() if pfad in l.read_text(encoding="utf-8")]
            auswahl.update(nutzer)
            if nutzer:
                gruende.append(f"{pfad} geändert, geladen von " + ", ".join(l.name for l in nutzer))

    if not auswahl:
        return [], "keine Lektion, kein Medium und keine zentrale Datei geändert, nichts zu prüfen"
    return sorted(auswahl), "; ".join(gruende)


def main():
    ref = sys.argv[1] if len(sys.argv) > 1 else ""
    lektionen, grund = auswaehlen(ref)
    print(f"Auswahl: {grund}", file=sys.stderr)
    for l in lektionen:
        print(l.name)

    zusammenfassung = os.environ.get("GITHUB_STEP_SUMMARY")
    if zusammenfassung:
        with open(zusammenfassung, "a", encoding="utf-8") as z:
            z.write(f"**Auswahl:** {grund} ({len(lektionen)} Lektionen)\n\n")


if __name__ == "__main__":
    main()
