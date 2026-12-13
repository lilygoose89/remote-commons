# Codebook: the single source of the Nomad Countries Index

Every Index number lives here. `site/build_site.py` reads only this folder for Index data, weights and scoring rules, and generates data.json, brief-data.json, window.NCI, the Index table and the country pages from it (through `index/codebook_bridge.py`).

- `views.json`: weights per view (a clean slot: survey-derived weights replace the `weights` block when they land), groups, Provisional threshold, minimum parts, coverage rule, Walk bonus, the internet scale (0 points at 25 Mbps, full marks at 400 Mbps), rank order and rounding.
- `columns/<key>.json`: one definition per fact: label, full name, tag, group, code map (raw category to shown code and points), missing-data rule, transform, sort, source, hover and methodology text, calls.
- `values/<key>.csv`: one row per country per fact (blank row when missing): raw value, shown value, note, source URL, last-checked date (or `unchecked` where no date is stored), verified flag.
- `countries.csv`: code, name, region.
- `overrides.csv` (optional): dated, sourced corrections applied in date order.
- `codebook.py`: loads, validates (the build stops on a missing source, an unmapped category, or weights that do not total 100), turns raw values into points and scores. It is the only scoring code in Python; `assets/nci.js` only re-weights the same points live, with the coverage and bonus rules passed in window.NCI.
- `tools/migrate_legacy.py`: the one-off migration from the old data files (13 Dec 2026). Do not re-run it after editing the codebook: it would overwrite the codebook with the old inputs.

To change a number, edit the CSV or JSON here, rebuild, and log the decision in CHANGELOG.md.
