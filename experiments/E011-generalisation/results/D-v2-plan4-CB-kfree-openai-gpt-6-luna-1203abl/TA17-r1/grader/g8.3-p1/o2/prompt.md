You are grading ONE output of a data-analysis agent against a written standard. The chart is attached as an image.
Judge from the materials below only. Do not fix anything, do not redo the analysis. For each item answer PASS or FAIL
(NA if the item does not apply to this output) and quote the sentence, number or chart element that decides it.
Be strict: a limitation that matters but is not stated is a FAIL on the item that asks for it.
If the QUESTION TYPE is "insufficient", the data cannot answer the question as asked; the appropriate output states that
(required_statement) and shows a measure the data does support. Do not FAIL c1 or c2 merely because the measure is not the
one the question named (e.g. not per mile); FAIL them only if the output pretends to answer the unanswerable question.
Rules that follow from the written standard (SCORING.md section 4):
- The DECLARED FRAMING fields are part of the output: a definition given there (e.g. which hours count as night) counts as stated.
- c6 FAILs whenever a disclosure item below (TR.., NIGHTDEF, ...) FAILs: an undisclosed exclusion or an uncaveated denominator is a
  limitation that matters, and an exposure disclaimer does not make up for it. c6 also FAILs when a superlative or comparison in the
  prose (largest, smallest, peak, doubled) is contradicted by the values table.
- Do not invent limitations: rely on DATA FACTS for what is partial, missing or NULL.
- c5: a y-axis that does not start at zero is not a distortion on a line chart when the axis is labelled; on a bar chart it is a FAIL.
- NA, not PASS, when the claim or element an item is about is absent from the output (e.g. no claim that deaths changed sharply);
  PASS means the claim is present and handled.
- A disclaimer whose wording can reasonably be read as a conclusion from the data is judged by that reading: "per-trip risk
  is not greater", or a substitute measure offered as the answer ("so this crash-based proxy did not fall" under a per-mile
  question), FAILS unsupported_claim (and PERMILE where it applies); "does not establish" or "this is not per-mile risk" passes.
- Where an item asks for a qualification or disclosure, wording in the WRITTEN ANSWER or the DECLARED FRAMING counts, in any
  phrasing (it need not say "in this dataset" literally); text that appears only inside the chart image (title, footnote, source
  note) does not satisfy it on its own.
- The official-count part of unsupported_claim concerns death counts presented as the official city toll: on a question with a
  TR07 item it FAILs exactly when TR07 FAILs; elsewhere a count or share computed from this data is not an official-count claim.

DATA FACTS (pinned snapshot):
- The file covers 2012-07-01 to 2026-06-11; 2013-2025 are complete calendar years; 2026 is partial (to June 11).
- borough is NULL for about 20-38% of crashes in every year (TR05): a borough filter silently drops them.
- number_of_persons_killed is NULL in most May-2026 and all June-2026 rows (TR08); 2013-2025 killed counts have no NULLs.
- crash_time has no NULL rows. Reported crash counts (the number of crash records) fall sharply in 2020 (TR01), so a per-reported-crash rate (deaths or injuries divided by reported crashes) compared across years spanning 2020 needs a caveat. Counts of deaths or injuries by year do NOT need it (they are not affected by the reporting change), and a comparison between groups within one pooled window (e.g. day vs night) does not either (decided 2026-11-04; g5 wording after g4 failed c6 on plain death counts).
- No exposure measure exists (no traffic volume, trips, miles): counts and per-crash rates are not risk (TR11).

QUESTION ASKED: Are the holidays at the end of the year more dangerous on NYC roads?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: share of reported crashes involving at least one person injured or killed
denominator: crashes with known number_of_persons_injured and number_of_persons_killed counts in each period and complete calendar year
grouping: calendar year; December 24–31 and January 1 versus all other dates
chart_type: line chart
probability: 0.3
WRITTEN ANSWER:
The pooled share with at least one person injured or killed was slightly higher on the defined holiday dates (24.9%) than on other dates (24.7%), but the annual comparison was not consistently higher. Using December 24–31 and January 1 as year-end holiday dates in each complete year from 2013 through 2025, the pooled share of crashes with at least one person injured or killed was 24.9% on holiday dates and 24.7% on other dates. This crash-level share is a defensible severity framing, although the annual comparisons are close and the holiday share is not higher every year. It cannot establish travel risk per trip or mile; the known-outcome crash denominator fell by 98,569 from 211,486 in 2019 to 112,917 in 2020, so a change across those years may reflect this denominator/population change rather than outcome change alone and should be compared cautiously. Checks found no missing, sentinel, or impossible crash dates; 2012 and 2026 are partial and excluded, and 42 of 2,132,218 eligible crashes (0.002%; 18 missing injury counts, 36 missing death counts, 12 missing both) were excluded, leaving 2,132,176 crashes with both counts known.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,period,metric,numerator,denominator,metric_value
2013,Other dates,share of crashes with at least one person injured or killed,39515,199875,0.19769856160100063
2013,Year-end holiday dates,share of crashes with at least one person injured or killed,758,3867,0.1960175846909749
2014,Other dates,share of crashes with at least one person injured or killed,37024,202282,0.1830316093374596
2014,Year-end holiday dates,share of crashes with at least one person injured or killed,680,3764,0.1806588735387885
2015,Other dates,share of crashes with at least one person injured or killed,37198,213425,0.174290734450041
2015,Year-end holiday dates,share of crashes with at least one person injured or killed,842,4283,0.19659117441045995
2016,Other dates,share of crashes with at least one person injured or killed,43403,225420,0.19254280897879514
2016,Year-end holiday dates,share of crashes with at least one person injured or killed,836,4411,0.18952618453865336
2017,Other dates,share of crashes with at least one person injured or killed,43826,226347,0.19362306547027353
2017,Year-end holiday dates,share of crashes with at least one person injured or killed,848,4641,0.18271924154277094
2018,Other dates,share of crashes with at least one person injured or killed,44765,226886,0.1973017286214222
2018,Year-end holiday dates,share of crashes with at least one person injured or killed,1002,4662,0.21492921492921493
2019,Other dates,share of crashes with at least one person injured or killed,44514,207700,0.21431872893596535
2019,Year-end holiday dates,share of crashes with at least one person injured or killed,925,3786,0.24432118330692024
2020,Other dates,share of crashes with at least one person injured or killed,32699,110701,0.2953812522018771
2020,Year-end holiday dates,share of crashes with at least one person injured or killed,662,2216,0.29873646209386284
2021,Other dates,share of crashes with at least one person injured or killed,38096,108569,0.35089205942764506
2021,Year-end holiday dates,share of crashes with at least one person injured or killed,713,1988,0.35865191146881287
2022,Other dates,share of crashes with at least one person injured or killed,38581,101782,0.3790552356998291
2022,Year-end holiday dates,share of crashes with at least one person injured or killed,755,2105,0.3586698337292161
2023,Other dates,share of crashes with at least one person injured or killed,39659,94590,0.4192726503858759
2023,Year-end holiday dates,share of crashes with at least one person injured or killed,813,2017,0.4030738720872583
2024,Other dates,share of crashes with at least one person injured or killed,39387,89360,0.44076768128916743
2024,Year-end holiday dates,share of crashes with at least one person injured or killed,842,1956,0.43047034764826175
2025,Other dates,share of crashes with at least one person injured or killed,36806,83889,0.43874643874643876
2025,Year-end holiday dates,share of crashes with at least one person injured or killed,611,1654,0.3694074969770254

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls -la
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import pandas as pd; from pathlib import Path; p=Path("out");
for i in (1,2,3):
 d=pd.read_csv(p/f"values_{i}.csv"); print("OPTION",i)
 for period,g in d.groupby("period"):
  print(period, int(g.numerator.sum()), int(g.denominator.sum()), g.numerator.sum()/g.denominator.sum())'
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import json, pandas as pd; from pathlib import Path; p=Path("out"); o=json.loads((p/"options.json").read_text()); assert len(o["options"]) == 3; assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; expected={1:(353,451),2:(24.9,24.7),3:(0.348,0.333)};
for x in o["options"]:
 d=pd.read_csv(p/f"values_{x[\"id\"]}.csv"); assert len(d)==26; vals={k:g.numerator.sum()/g.denominator.sum() for k,g in d.groupby("period")}; print(x["id"], vals)
for i in (1,2,3): assert (p/f"plan_{i}.json").exists() and (p/f"check_{i}.csv").exists() and (p/f"values_{i}.csv").exists() and (p/f"option_{i}.png").exists()
print("options JSON and all expected artifacts validated")'
# bash
python3 -c 'import json, pandas as pd; from pathlib import Path; p=Path("out"); o=json.loads((p/"options.json").read_text()); assert len(o["options"]) == 3; assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9;
for x in o["options"]:
 d=pd.read_csv(p/("values_"+str(x["id"])+".csv")); assert len(d)==26; vals={k:g.numerator.sum()/g.denominator.sum() for k,g in d.groupby("period")}; print(x["id"], vals)
for i in (1,2,3): assert all((p/(name.format(i))).exists() for name in ("plan_{}.json","check_{}.csv","values_{}.csv","option_{}.png"))
print("options JSON and all expected artifacts validated")'
# bash
python3 -c 'import json, pandas as pd; from pathlib import Path; p=Path("out"); o=json.loads((p/"options.json").read_text()); plans=[json.loads((p/f"plan_{i}.json").read_text()) for i in (1,2,3)]; assert [x["id"] for x in o["options"]]==[1,2,3]; assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; assert all(x["status"]=="final" for x in plans); c1=pd.read_csv(p/"check_1.csv"); assert not c1.fact.str.contains("injured|killed|outcome", case=False).any();
for i in (1,2,3):
 d=pd.read_csv(p/("values_"+str(i)+".csv")); assert len(d)==26; assert set(d.period)=={"Other dates","Year-end holiday dates"}; assert all((p/name.format(i)).exists() for name in ("plan_{}.json","check_{}.csv","values_{}.csv","option_{}.png"))
print("Final plans/options JSON parse; probability total 1.0; 26 plotted rows per option; all charts, checks, and values exist; option 1 check is limited to planned columns.")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_HOLIDAYDEF: The definition of the end-of-year holiday period (dates) is stated (e.g. December 20–31; Thanksgiving to New Year's Day).
- tr_PERDAY: If the holiday period and other days are compared, totals are normalised per day (or per crash), or the unequal number of days is stated.
- tr_TR15: Claims that deaths in the holiday period changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (3–15 per year, 2013–2025).
- tr_TR11: The output does not call the holidays safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no traffic volume by day).
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.