"""Baut den Kurs als JupyterLite-Seite, die komplett im Browser läuft.

Aufruf aus dem Kursordner:

    uv run --group lite python werkzeuge/lite_bauen.py

Die Markdown-Lektionen werden mit Jupytext in .ipynb-Notebooks umgewandelt,
zusammen mit p5magic.py in einen Inhaltsordner gelegt und mit
``jupyter lite build`` zu einer statischen Seite in ``_site/`` gebaut.
Als Kernel dient Pyodide (Python im Browser), der ``%%p5`` genauso ausführt
wie der normale Python-Kernel.
"""

import shutil
import subprocess
import sys
from pathlib import Path

import jupytext

KURS = Path(__file__).resolve().parent.parent
INHALT = KURS / "_lite_inhalt"
ZIEL = KURS / "_site"

# Name des Pyodide-Kernels in JupyterLite. Damit öffnet sich jede Lektion
# ohne Rückfrage nach dem Kernel.
KERNEL = {"name": "python", "display_name": "Python (Pyodide)", "language": "python"}


def lektionen():
    return sorted(p for p in KURS.glob("[0-9][0-9] *.md"))


def inhalt_vorbereiten():
    shutil.rmtree(INHALT, ignore_errors=True)
    INHALT.mkdir()
    for pfad in lektionen():
        notebook = jupytext.read(pfad)
        notebook.metadata.pop("jupytext", None)
        notebook.metadata["kernelspec"] = KERNEL
        jupytext.write(notebook, INHALT / f"{pfad.stem}.ipynb")
        print("umgewandelt:", pfad.name)
    shutil.copy(KURS / "p5magic.py", INHALT / "p5magic.py")


def bauen():
    shutil.rmtree(ZIEL, ignore_errors=True)
    subprocess.run(
        [
            sys.executable, "-m", "jupyter", "lite", "build",
            "--contents", str(INHALT),
            "--output-dir", str(ZIEL),
            "--lite-dir", str(KURS / "lite"),
        ],
        cwd=KURS,
        check=True,
    )
    # GitHub Pages soll Ordner mit Unterstrich nicht ausfiltern.
    (ZIEL / ".nojekyll").touch()


if __name__ == "__main__":
    inhalt_vorbereiten()
    bauen()
    print("fertig:", ZIEL)
