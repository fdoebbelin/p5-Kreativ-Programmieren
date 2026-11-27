"""Fasst ```javascript-Blöcke in <!-- #region --> ein, damit Jupytext sie als Text lässt.

Ohne die Markierung würde Jupytext daraus eine ausführbare %%javascript-Zelle machen.
Aufruf: python werkzeuge/lesebeispiele.py *.md   (bereits eingefasste Blöcke bleiben unverändert)
"""
import re
import sys
from pathlib import Path

MUSTER = re.compile(r"(?<!<!-- #region -->\n)(```javascript\n.*?\n```)\n", re.S)

for name in sys.argv[1:]:
    pfad = Path(name)
    alt = pfad.read_text(encoding="utf-8")
    neu = MUSTER.sub(lambda m: f"<!-- #region -->\n{m.group(1)}\n<!-- #endregion -->\n", alt)
    if neu != alt:
        pfad.write_text(neu, encoding="utf-8")
        print("eingefasst:", name)
