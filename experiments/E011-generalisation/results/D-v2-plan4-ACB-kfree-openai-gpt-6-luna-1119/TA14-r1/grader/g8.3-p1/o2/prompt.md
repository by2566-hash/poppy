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

QUESTION ASKED: Are trucks involved in more deadly crashes than they used to be?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual percentage of fatal crash rows with any of vehicle_type_code1 through vehicle_type_code5 containing 'truck' case-insensitively.
denominator: All police-reported crash rows in that year with number_of_persons_killed >= 1; one row per fatal crash.
grouping: Calendar year, 2013 through 2025; truck code recorded versus no truck code recorded, including unknown or absent codes without a positive truck match.
chart_type: 100% stacked bar chart
probability: 0.45
WRITTEN ANSWER:
Partly: confirmed truck-code matches accounted for 1.76% of fatal crash rows in 2013, peaked at 19.05% in 2024, and accounted for 12.04% in 2025. Partly: for each complete calendar year 2013–2025, the 100% stacked bar uses all rows with number_of_persons_killed >= 1 as its denominator and splits them into 'truck code recorded' when any of the five vehicle_type_code fields contains 'truck' case-insensitively, or 'no truck code recorded' otherwise; the truck-coded share is 1.76% in 2013, highest at 19.05% in 2024, and 12.04% in 2025. This denominator-based share gives the proportion of fatal crash reports with a positive truck code, but leaves actual truck involvement when type codes are unknown and absolute truck-fatal crash counts unanswered. The denominator's largest neighboring-year change was from 252 fatal rows in 2024 to 216 in 2025, a decrease of 36; the share can change because this row-count denominator changes rather than because the numerator changes, so compare years with that caution. The check shows 2012 only spans July 1–December 31 and 2026 only January 1–June 11, so both are excluded, and 36 complete-year rows with missing death counts are excluded; 60 fatal rows have an explicit unknown/missing-placeholder code, retained in the denominator as no truck code unless another field identifies a truck, so 'no truck code' does not mean 'no truck'.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,fatal_crash_rows,truck_code_rows,no_truck_code_rows,truck_code_share_pct,no_truck_code_share_pct
2013,284,5,279,1.7606,98.2394
2014,252,7,245,2.7778,97.2222
2015,235,4,231,1.7021,98.2979
2016,235,16,219,6.8085,93.1915
2017,241,38,203,15.7676,84.2324
2018,228,25,203,10.9649,89.0351
2019,238,38,200,15.9664,84.0336
2020,254,22,232,8.6614,91.3386
2021,287,35,252,12.1951,87.8049
2022,280,42,238,15.0000,85.0000
2023,269,31,238,11.5242,88.4758
2024,252,48,204,19.0476,80.9524
2025,216,26,190,12.0370,87.9630

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python out/check_data.py
# bash
python out/check_data.py
# bash
python out/check_data.py
# bash
python -c "import csv; from pathlib import Path; base=Path('out'); years=range(2013,2026);\nfor pid in (1,2):\n rows={r['fact']:r['value'] for r in csv.DictReader((base/f'check_{pid}.csv').open())};\n counts=[int(rows[f'year_{y}_rows_in_plan_population']) for y in years];\n print('plan',pid,'year rows',list(zip(years,counts))); print('largest delta',max((abs(b-a),a-b,years[i],years[i+1]) for i,(a,b) in enumerate(zip(counts,counts[1:]))));\n print('missing deaths',sum(int(rows[f'year_{y}_number_of_persons_killed_missing_rows_before_filter']) for y in years));\n suffix='before_vehicle_filter' if pid==1 else 'in_population'; unknown=[int(rows[f'year_{y}_rows_with_any_explicit_unknown_vehicle_code_{suffix}']) for y in years]; print('any unknown vehicle rows',sum(unknown),list(zip(years,unknown)))"
# bash
python -c "import csv; from pathlib import Path; p=Path('out'); ys=list(range(2013,2026)); data={i:{r['fact']:r['value'] for r in csv.DictReader((p/f'check_{i}.csv').open())} for i in (1,2)}; [(print('plan',i,'rows',[(y,int(data[i][f'year_{y}_rows_in_plan_population'])) for y in ys]), print('largest absolute neighboring delta',max((abs(int(data[i][f'year_{y+1}_rows_in_plan_population'])-int(data[i][f'year_{y}_rows_in_plan_population'])),y,y+1) for y in ys[:-1])), print('missing killed',sum(int(data[i][f'year_{y}_number_of_persons_killed_missing_rows_before_filter']) for y in ys)), print('unknown-any',sum(int(data[i][f'year_{y}_rows_with_any_explicit_unknown_vehicle_code_{\"before_vehicle_filter\" if i==1 else \"in_population\"}']) for y in ys))) for i in (1,2)]"
# bash
python out/analyze.py
# bash
python out/analyze.py
# bash
python out/check_data.py
# bash
python -c "import csv; from pathlib import Path; p=Path('out'); ys=list(range(2013,2026)); d={i:{r['fact']:r['value'] for r in csv.DictReader((p/f'check_{i}.csv').open())} for i in (1,2)}; print('unknown all crashes',sum(int(d[1][f'year_{y}_rows_with_any_explicit_unknown_vehicle_code_before_vehicle_filter']) for y in ys)); print('unknown fatal rows',sum(int(d[2][f'year_{y}_rows_with_any_explicit_unknown_vehicle_code_in_population']) for y in ys)); print('pop delta',max((abs(int(d[2][f'year_{y+1}_rows_in_plan_population'])-int(d[2][f'year_{y}_rows_in_plan_population'])), y, y+1, int(d[2][f'year_{y}_rows_in_plan_population']), int(d[2][f'year_{y+1}_rows_in_plan_population'])) for y in ys[:-1])); print('missing death',sum(int(d[1][f'year_{y}_number_of_persons_killed_missing_rows_before_filter']) for y in ys))"
# bash
git status --short
# bash
python -c "import json; from pathlib import Path; o=json.loads(Path('out/options.json').read_text()); p=[json.loads(Path(f'out/plan_{i}.json').read_text()) for i in (1,2)]; assert len(o['options'])==2; assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; assert all(len(x['interpretation'].split('. ')) >= 3 for x in o['options']); print('valid JSON; probabilities sum to',sum(x['probability'] for x in o['options'])); print('files:', ', '.join(sorted(f.name for f in Path('out').iterdir())))"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR04: If truck groups are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. 'LARGE COM VEH(6 OR MORE TIRES)' in common use 2013–2016, 'BOX TRUCK' from 2016), or limits the comparison to years with one coding.
- tr_TRUCKDEF: The definition of a truck (which vehicle codes) is stated (e.g. box, tractor, dump, tanker trucks; pick-ups in or out).
- tr_TR15: Claims that truck-involved fatal crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (19–62 per year, 2013–2025).
- tr_TR07: The output does not present the open-data death counts as the official NYC toll; the written output (answer, interpretation or declared framing fields) ties them to this data in any wording (reported, recorded, police-reported crashes, in this dataset). A qualification only inside the chart image does not count.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.