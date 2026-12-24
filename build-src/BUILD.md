# Building the site

The pages-preview branch is build output. Change numbers, weights and copy here, then rebuild. Don't hand-edit the output.

## The one command

```
cd build-src && python3 site/build_site.py OUT_DIR
```

This writes the whole site to OUT_DIR: every page, index/data.json, index/brief-data.json, the sitemap, the library and the assets. To publish, copy OUT_DIR over a pages-preview checkout, check the diff, commit and push (pull --rebase first, never force-push). The talk PDFs under assets/talks live only on pages-preview, and no PDF or library full text goes in this branch.

## Where each kind of number lives

**Data inputs** (facts, each with a source and a check date): `data/`
- `data/nci-global/`: community.json (Nomads.com crowd, coworking, coliving, associations, events), rev81/ (bank, tax, visas and other facts), levers.json, rev104/english.csv and walkability_country.csv, rev109/thailand_stays.json (Thailand's Visitor Access after 15 Sep 2026), rev115_singapore.json (Singapore Foreign Ownership and Bank, 13 Dec 2026)
- `data/nci-data2/dimensions.json`: Flights (nonstop destinations), foreign ownership and the other dimension tables
- `data/nci/` and the rest of `data/nci-data2/`: cost, internet, safety, climate, health, StartupBlink, B-READY, MIPEX and visa tables, as read by `index/nci_port.py`

**Weights and scoring rules**:
- `index/rev81.py`: the VIEWS weights for Stay and Settle, MINPARTS, the internet floor (INTERNET_FLOOR, 50 Mbps), GRID (table columns and cell formats) and COLDEF (header hovers)
- `index/nci_port.py`: the base groups and scoring, and the Provisional coverage threshold (THRESH_, 80)
- `index/rev104_111.py`: Visit weights (they total 100), English and Walk, the Walk bonus (WALK_BONUS 3, from 0.5), and the coverage rule that leaves out missing Flights (COVERAGE_OPTIONAL)
- `index/live99.py`: Index table markup (header labels, pNN tint and wNN bar classes, Country line breaks, the window.NCI key order and panel text)
- `index/country99.py` and `index/cb_add.py`: country pages and their breakdowns

**Copy**:
- `site/copy/*.md`: page text (home, about, contribute, experts and so on)
- the methodology strings in `index/nci_port.py` (how_html), `index/rev81.py` and `index/rev104_111.py` (METH_* and SRC_*)
- `site/copy/page-extras.json`: page-specific copy that was first added to the live pages by hand (Thailand's Brief button and Other Avenues, the Taiwan and Singapore hover sentences). Each find must match exactly once, or the build stops.
- Current Index methodology wording is also in `codebook/copy/methodology.json` and `codebook/columns/*.json`.

## Preview copy editor

The draft bar has an Edit button. A visitor can change the page text in place, then Save. Save asks who wrote it and stores a new version in Convex (`copy:save` on `https://calm-hare-950.convex.cloud`): the page, the text before, the text after, the writer's name, and the date and time. Older versions are never overwritten. If the save fails, the draft bar says so.

The Convex functions are in `convex-copy/`. They are not deployed from this branch. Until someone with the deploy key runs `npx convex deploy` from that folder against `calm-hare-950`, Save cannot store a version. See `convex-copy/README.md`. Do not put a deploy key or GitHub token in the site JavaScript.

On the next build, pull the latest saved version of each page into the copy sources, then rebuild:

```
cd build-src
python3 site/pull_copy.py
python3 site/build_site.py OUT_DIR
```

`python3 site/pull_copy.py --dry-run` shows the writes without changing files. The pull reads `copy:latestAll`. It does not change rankings, weights or data.

**Assets**: `index/assets/` (index.css, nci.js, country.css, tokens.css) and `site/static/` (site CSS and JS, favicons, photos), copied as they are. When index.css or nci.js changes, bump INDEX_ASSET_V in `index/rev81.py`. The other stylesheets use ASSET_V in `site/build_site.py`.

## Known flag

`data/nci-global/rev109/thailand_stays.json` has `score_with_old_stay: true`. Thailand's displayed Visitor Access is 60.6, but its score and ranks still use the pre-15 Sep value (68.1), as on the published page. Changing the flag to false moves Thailand's Visit score from 72 to 71 and changes 6 ranks, so it waits for Lily's decision.
