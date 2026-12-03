"""Write the Google Sans advance widths that build.py uses to size pills and labels.

Usage (from the deck folder):
  python3 -I _build/make_widths.py fonts _build/googlesans_widths.json

Reads the deck's own font files, so the widths match what the browser draws. Needs fontTools and brotli
(for WOFF2). Widths are in thousandths of the font size, for weights 400, 500, 600 and 700; kerning is
ignored, which errs slightly wide.
"""
import json, os, sys

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

FONT_DIR, OUT = sys.argv[1], sys.argv[2]
FILES = ("GoogleSans-normal-latin.woff2", "GoogleSans-normal-greek.woff2", "GoogleSans-normal-symbols.woff2")
CHARS = [chr(c) for c in range(0x20, 0x7F)] + list("·→←↔εΣπ≈≥≤−…×‖")
WEIGHTS = (400, 500, 600, 700)

table = {}
for wght in WEIGHTS:
    widths = {}
    for name in FILES:
        font = instantiateVariableFont(TTFont(os.path.join(FONT_DIR, name)), {"wght": wght})
        upm, cmap, hmtx = font["head"].unitsPerEm, font.getBestCmap(), font["hmtx"]
        for ch in CHARS:
            if ch not in widths and ord(ch) in cmap:
                widths[ch] = round(hmtx[cmap[ord(ch)]][0] * 1000 / upm)
    table[str(wght)] = widths

with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(table, fh, ensure_ascii=False, indent=0, sort_keys=True)
    fh.write("\n")
print("wrote", OUT, {w: len(v) for w, v in table.items()})
