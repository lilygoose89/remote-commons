# Codebook changelog (one line per value or rule change)

- 2026-12-13: Codebook created from the published inputs (pages-preview rev128). Every value, source and check date carried over unchanged.
- 2026-12-13: Internet gate removed (Lily, rev126): slow internet only lowers the Internet score; default order is Provisional status, then score.
- 2026-12-13: Internet points = clamp((Mbps - 25) / (400 - 25), 0, 1). 25 Mbps is the US FCC broadband benchmark (2015 to 2024); the 400 Mbps cap is Lily's.
- 2026-12-13: D1 applied: Thailand's Visitor Access is scored on the 30-day value it shows (60.6 of 100), not the old 60-day value (68.1). Visit score 72 to 71.
- 2026-12-13: D19 applied: Singapore's policyScore is recomputed by the stated formula on published data, 15 (was a hand-edited 16).
- 2026-12-13: D18 applied: country pages are regenerated from the codebook, so "How the Points Work" shows the current Visit weights.
- 2026-12-13: Climate switched to the plain average of each country's published Nomad HQ Comfort Index city scores (https://thenomadhq.com/comfort-index, checked 13 Dec 2026), 0 to 100, one decimal. 172 countries covered; the 22 with no Nomad HQ city are blank and show a dash. Lily: use someone else's published scores rather than a dataset we build; permission from Nomad HQ is a to-do before launch.
- 2026-12-13: Weights replaced by the four-source weights (Borda count + rank-order centroid; Grider 2022, Bruns & Lee 2023, Flatio 2023, Cook & Hannonen 2026). Tax, bank and the Settle path are editorial. English now weighs 1 in Stay and Settle. Walk bonus set to 0.
- 2026-12-13: Missing columns take the median of the countries that have the column (views.json missing_fill; OECD/JRC Handbook 2008, pp.24, 55-56). Coverage and Provisional unchanged.
- 2026-12-13: Internet Speed methodology paragraph (columns/internet.json text.methodology) now cites the FCC 25/3 Mbps benchmark with its source and checked date, credits the 400 Mbps cap to me (Lily), and gives the reason for 400 from the index data: median 175.39 Mbps, 9 of 155 at or above 400, 38 at or above 300, 71 at or above 200.
- 2026-12-13: Stage 2, push A: each grid column's position, label, display rule, sort rule, code meanings, source and hover text now live in columns/<key>.json (columns/entre.json added); index/codebook_present.py builds the grid, headers, cell hovers and sort values from them. No value, score or rank changes.
