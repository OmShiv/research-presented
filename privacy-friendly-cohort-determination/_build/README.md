# Rebuilding the deck

The deck itself needs no build: `index.html`, `deck.css` and `deck.js` are what the site serves. This folder regenerates the inline SVG figures in `index.html`. GitHub Pages skips folders that start with an underscore, so none of this is served.

- `index.src.html`: the deck with placeholders where the figures go. Edit slide text and speaker notes here. The notes are also the speaker script (`index.html?script`), so there is one copy of the words.
- `build.py`: draws the figures and writes `index.html`. It needs only Python 3.
- `reid_series.json`: the re-identification series behind the uniqueness chart. `dump_reid.py` produces it by running the paper's own `reid_sim.py` (in the arXiv ancillary files) with the paper's seed.
- `qr_arxiv.json`: the QR code matrix for https://arxiv.org/abs/2609.36153 on the last slide. `make_qr.py` writes it and needs `segno`.
- `googlesans_widths.json`: Google Sans character widths, so pills and labels in the figures fit their text. `make_widths.py` reads them from the deck's own font files in `fonts/` and needs `fonttools` and `brotli`.

```
python3 -I _build/build.py _build/index.src.html _build/reid_series.json index.html
python3 -I _build/dump_reid.py <folder holding reid_sim.py> _build/reid_series.json   # only if the simulation changes; needs numpy
python3 -I _build/make_qr.py _build/qr_arxiv.json                                     # only if the link changes; needs segno
python3 -I _build/make_widths.py fonts _build/googlesans_widths.json                    # only if the fonts change; needs fonttools, brotli
```

Speaker notes use three marks that the presenter window and the script view style: `<p class="anchor">` for the one-line "if you lose your place" message, `<span class="cue">[...]</span>` for actions that are not spoken, and `<p class="bridge">` for the sentence that leads into the next slide.
