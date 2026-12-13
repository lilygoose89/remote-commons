# Design Playbook

## Index Controls

- Primary view controls versus secondary filters: Visit, Stay, Settle and Set Your Own Weights form one primary row, side by side, with stronger visual weight (a segmented control for the three views, Set Your Own Weights right beside it). The country search and the region filter sit below in a quieter secondary row.
- No sort dropdown. Sorting happens on the clickable table header cells.
- No weight presets Lily did not ask for (for example "Policy Only").
- Keep the controls area free of helper or explanatory lines. If a view needs explaining, put it in a light hover info box.
- Relative spacing: use %, rem, flex or grid fractions for spacing and sizing, never fixed pixel values, so the layout stays smooth and consistent.

## Index on Phones

- Below 760px, each Index row shows only the rank, the country and the score bar. Every raw data column and the score number are hidden; the raw data lives on the country page, which opens when a row is tapped. There is no expand and no copy feature on phones.
- One quiet line above the table says the full table is best viewed on desktop.
- The Score header stays above the bars so the list can still be sorted by score, and Country sorts A to Z. Sorting never changes widths or layout.
- Tablet widths from 760px to 1023px keep the earlier compact list, and the desktop table from 1024px is unchanged.
- On phones the country column is only as wide as typical names (8.25rem); longer names and region labels wrap onto a second line, and the score bar fills all the remaining width to the right margin, with the Score header aligned to the bar's left edge. No dead space between the country and the bar.
