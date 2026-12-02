# Rebuilding the deck

The deck itself needs no build: `index.html`, `deck.css` and `deck.js` are what the site serves. This folder regenerates the inline SVG figures in `index.html`. GitHub Pages skips folders that start with an underscore, so none of this is served.

- `index.src.html`: the deck with placeholders where the figures go. Edit slide text and notes here.
- `build.py`: draws the figures and writes `index.html`.
- `reid_series.json`: the re-identification series behind the uniqueness chart. `dump_reid.py` produces it by running the paper's own `reid_sim.py` (in the arXiv ancillary files) with the paper's seed.

```
python3 -I _build/build.py _build/index.src.html _build/reid_series.json index.html
python3 -I _build/dump_reid.py <folder holding reid_sim.py> _build/reid_series.json   # only if the simulation changes; needs numpy
```
