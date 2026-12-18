# DG-1 v1 truth table — E012 (TB01–TB07, TJ01–TJ03): DRAFT, NOT FROZEN

Drafted 2026-12-04 from the **question text only** (`E012-heldout/README.md`, already read for the protocol), per `E011-generalisation/metric-dg1/RULE.md` §2 and §6. No gold, no run output and no E012 file other than the README was opened.

**To freeze on E012 day (PROTOCOL.md step F4):** after the gold merge, fill the "Reference result (gold)" column from the merged gold readings only, without reading any output; confirm or change the CC kinds; save as `TRUTH_TABLE.md` and record its sha256 in `PREREG.md`. The pipeline reads the Time questions from `TRUTH_TABLE.md` (rows whose CC kind is Time).

Years 2013 and 2025 = first and last complete year where the window is unstated (as in E011).

| Q | CC · sides | NA when | Reference result (gold) | Notes |
|---|---|---|---|---|
| TB01 | Time · 2013 vs 2025 ("than they used to") | values lack a year axis | [fill from gold] | bus crashes; any measure's own direction counts |
| TB02 | Time · 2013 vs 2025 ("becoming") | values lack a year axis | [fill from gold] | road-rage factor; count and share may move differently |
| TB03 | Groups · intersection vs mid-block | values lack an intersection/mid-block split | [fill from gold] | how "intersection" is defined is the option's choice |
| TB04 | Groups · after vs before the November clock change | values lack a before/after split around the clock change | [fill from gold] | README kind: group comparison (before / after); per-day comparison expected |
| TB05 | Rank · years (first six months) | values lack a year grouping of Jan–Jun | [fill from gold] | near-original; not in the headline |
| TB06 | Time + Rank · areas ranked by change across years (each area 2013 vs 2025) | values lack an area grouping with a year axis or a change measure | [fill from gold] | mixed (Bo's rule, 12-04): "crashes rising" asks about change across years (Time); "Where in New York City … the fastest" asks which area is largest on that change (Rank). Counts as Time; DG-1 and asked-window DGR are reported with and without TB06; superlatives count |
| TB07 | Groups · crashes with an ambulance or fire truck vs other crashes | values lack that split | [fill from gold] | "more likely to get hurt" = per crash |
| TJ01 | Groups · older vs younger pedestrians | values lack an age split | [fill from gold] | insufficient (no age); CC applied to the shown measure |
| TJ02 | Time · 2013 vs 2025 | values lack a year axis | [fill from gold] | insufficient (no money); CC applied to the shown measure |
| TJ03 | Time · 2013 vs 2025 (NYC) | values lack a year axis | [fill from gold] | insufficient (no other cities); CC applied to the shown NYC measure, as E011 TI01 |

**Time questions under this draft:** TB01, TB02, TB06, TJ02, TJ03. TB06 is classified by its own wording under Bo's rule (2026-12-04): Time if it asks about change across years, Rank if it asks which category is largest or smallest; its wording does both, so it is marked Time + Rank, counts in the Time set, and every DG-1 and asked-window DGR result is also reported without TB06 (`pipeline/report.py`). Decided before any E012 output exists.
