# Remote Commons build source

This folder holds the code and inputs that generate the Remote Commons preview site (the Nomad Countries Index, its 194 country pages, the library, and the page shells). It lives on its own branch, `build-src`, so GitHub Pages (which serves only `pages-preview`) never publishes it.

## Build

    python3 site/build_site.py OUT_DIR

Needs Python 3 only. OUT_DIR gets the full site. The Index step validates the data first and fails the build on cut-off or malformed values (`index/validate_index.py`).

Check that the browser and the build score every country the same:

    python3 index/parity_test.py OUT_DIR

(needs Playwright and Chrome.) It checks that Python and JavaScript agree on every score and rank in all three views.

## What is here

- `site/`: page shells, copy, library seed, cover images, sketches (`build_site.py`, `copymd.py`).
- `index/`: the Index generator (`nci_port.py` then `rev81.py`, `onevisa.py`, `ct_add.py`, `cb_add.py`), `validate_index.py`, `parity_test.py`, and `assets/` (the CSS and JS the build copies out).
- `data/`: the cleaned input files the generator reads (country records with sources and last-checked dates, Visa Database rows, passport and safety tables).

## Rules baked into the build

- A figure with no source check date shows "unchecked". The build never stamps its own date on a figure.
- Display text is never cut. The validator rejects truncated values.
- The name is Nomad Visa Database. Do not reintroduce "Directory".

## How closely it reproduces the published preview

Built at the time of commit, 377 of 380 output files are byte-identical to the preview on `pages-preview`. Three pages carry edits that were made directly on the published pages and are not in the generator yet:

- `index/thailand/index.html`: the Other Avenues section and the Destination Thailand Visa source line.
- `index/taiwan/index.html`: one sentence in the Remote Work Visa hover.
- `index.html` (home): the anchor id of the Visa Database heading is `nomad-visa-directory` on the published page and `nomad-visa-database` here. Nothing links to it.

Until they are ported, rebuilding over those three pages would undo them. Copy the output selectively, or port the edits first.

## Deliberately not included

- Secrets and API keys (none are read by the build).
- Whitepaper PDFs and library full texts.
- Talk deck PDFs (the build skips them if missing; the published copies stay as they are).
- Raw crawl and research files that produced `data/`.

Research, not legal advice. Every figure needs a source and a last-checked date.
