"""Write the QR code matrix for the arXiv link to qr_arxiv.json (build.py draws it as inline SVG).

Usage: python3 -I make_qr.py OUT_JSON      (needs: pip install segno)
"""
import json, sys
import segno

URL = "https://arxiv.org/abs/2609.36153"
qr = segno.make(URL, error="m", micro=False)
rows = ["".join("1" if m else "0" for m in row) for row in qr.matrix]
json.dump({"url": URL, "version": qr.version, "error": qr.error, "rows": rows}, open(sys.argv[1], "w"), indent=1)
print("wrote", sys.argv[1], "version", qr.version, "error", qr.error, "size", len(rows))
