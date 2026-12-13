# Codebook changelog (one line per value or rule change)

- 2026-12-13: Codebook created from the published inputs (pages-preview rev128). Every value, source and check date carried over unchanged.
- 2026-12-13: Internet gate removed (Lily, rev126): slow internet only lowers the Internet score; default order is Provisional status, then score.
- 2026-12-13: Internet points = clamp((Mbps - 25) / (400 - 25), 0, 1). 25 Mbps is the US FCC broadband benchmark (2015 to 2024); the 400 Mbps cap is Lily's.
- 2026-12-13: D1 applied: Thailand's Visitor Access is scored on the 30-day value it shows (60.6 of 100), not the old 60-day value (68.1). Visit score 72 to 71.
- 2026-12-13: D19 applied: Singapore's policyScore is recomputed by the stated formula on published data, 15 (was a hand-edited 16).
- 2026-12-13: D18 applied: country pages are regenerated from the codebook, so "How the Points Work" shows the current Visit weights.
- 2026-12-13: Climate switched to the plain average of each country's published Nomad HQ Comfort Index city scores (https://thenomadhq.com/comfort-index, checked 13 Dec 2026), 0 to 100, one decimal. 172 countries covered; the 22 with no Nomad HQ city are blank and show a dash. Lily: use someone else's published scores rather than a dataset we build; permission from Nomad HQ is a to-do before launch.
