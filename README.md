# Research talks

Slides for talks on published research by Om Shankar Tiwari. Each talk is a folder with a self-contained deck (plain HTML, CSS and JavaScript, no build step and no external requests).

Live at <https://omshankar.app/research/presented/>, served from this repository's GitHub Pages site.

| Talk | Venue | Paper |
| --- | --- | --- |
| [Privacy-Friendly Cohort Determination](privacy-friendly-cohort-determination/) | AISSA 2026 (IEEE), December 2026 | [arXiv:2609.36153](https://arxiv.org/abs/2609.36153) |

## Presenting

Open a deck and press `?` for the keys. The main ones:

- Right, Left, Space, Page Down, Page Up: next and previous slide (works with presentation clickers).
- `P`: presenter window with notes, the next slide and a timer, kept in step with the audience window.
- `N`: notes under the slide. `O`: overview. `F`: full screen. `B`: black screen.
- Add `?script` to a deck's URL for the speaker script: each slide's thumbnail, timing and words to say, ready to print. It is built from the same notes the presenter window shows.

To export a PDF, open the deck and print to PDF in landscape. Add `?print-notes` to the URL to include the notes.

## How the domain works

GitHub Pages serves this repository at `omshiv.github.io/research-presented/`. A small Cloudflare Worker in [`_worker/`](_worker/) answers `omshankar.app/research/presented/*` and returns the matching Pages file, so every link stays on `omshankar.app`. GitHub Pages skips folders that start with an underscore, so the Worker code is not part of the site.

Deploy the Worker with the Cloudflare CLI from `_worker/`: `npm install`, then `cf deploy`.

## Sources

Slide text and figures restate the papers; each paper's arXiv page gives its license.

The decks use Google Sans, served from each deck's `fonts/` folder under the SIL Open Font License 1.1 (`fonts/OFL.txt`).
