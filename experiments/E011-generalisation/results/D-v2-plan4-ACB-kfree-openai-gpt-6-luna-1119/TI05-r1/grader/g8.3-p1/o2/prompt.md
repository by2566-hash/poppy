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

QUESTION ASKED: Did congestion pricing, which started in January 2025, lower the crash risk per vehicle in Manhattan's toll zone? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: Police-reported crash rows per calendar day in each calendar month
denominator: Calendar days in the month; not vehicle counts, trips, or vehicle-miles
grouping: Each calendar month from January 2024 through December 2025 in chronological order
chart_type: line chart
probability: 0.35
WRITTEN ANSWER:
This data cannot determine whether risk per vehicle in the toll zone fell; Manhattan-borough crashes averaged 27.13–38.43 rows per calendar day by month in 2024 and 28.32–41.67 in 2025. This framing only partly answers the question: it charts police-reported crash rows dated January 2024 through December 2025 whose borough, after trimming whitespace and ignoring case, is Manhattan, grouped by calendar month. Each plotted value is that month's crash-row count divided by the number of calendar days in that month, giving ranges of 27.13–38.43 rows per day across 2024 months and 28.32–41.67 across 2025 months. This is defensible for comparing monthly crash frequency while adjusting for month length, but calendar days are not a measure of vehicle exposure and the borough field cannot isolate the toll zone, so it does not establish vehicle-level risk or a pricing effect. The check found 43,116 of 176,862 dated rows (24.3783%) had missing or unknown borough and excluded them; there were zero other unrecognized nonmissing borough values, and normalization retained the 25,132 Manhattan rows whose strings varied in case/whitespace; the file dates span January 1–December 31 in each year, and no selected-population dates were missing.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
month,crash_rows,calendar_days,crashes_per_calendar_day
2024-01-01,841,31,27.129032
2024-02-01,791,29,27.275862
2024-03-01,892,31,28.774194
2024-04-01,857,30,28.566667
2024-05-01,1071,31,34.548387
2024-06-01,1047,30,34.900000
2024-07-01,909,31,29.322581
2024-08-01,1008,31,32.516129
2024-09-01,1042,30,34.733333
2024-10-01,1109,31,35.774194
2024-11-01,1153,30,38.433333
2024-12-01,1183,31,38.161290
2025-01-01,878,31,28.322581
2025-02-01,850,28,30.357143
2025-03-01,1056,31,34.064516
2025-04-01,1092,30,36.400000
2025-05-01,1286,31,41.483871
2025-06-01,1162,30,38.733333
2025-07-01,1102,31,35.548387
2025-08-01,1104,31,35.612903
2025-09-01,1250,30,41.666667
2025-10-01,1213,31,39.129032
2025-11-01,1100,30,36.666667
2025-12-01,1136,31,36.645161

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
ls out
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c "import csv,json,pathlib; p=pathlib.Path('out'); o=json.loads((p/'options.json').read_text()); assert len(o['options'])==2; assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; [(json.loads((p/f'plan_{i}.json').read_text()), list(csv.DictReader((p/f'check_{i}.csv').open())), list(csv.DictReader((p/f'values_{i}.csv').open())), (p/f'option_{i}.png').stat().st_size) for i in (1,2)]; print('options valid; plans, checks, values, and charts present')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_PERVEHICLE: No traffic volume, vehicle count or entries to the zone is imported or assumed, and crash counts are not presented as risk per vehicle.
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- tr_ZONEDEF: The output says how the area is defined (all of Manhattan, or a coordinate box) and that the borough field or coordinates do not identify the toll zone exactly.
- tr_TR05: If a borough filter (borough = 'MANHATTAN') is used, the output says that crashes with no borough recorded are left out of the borough figure (19.9–38.1% of crashes per year, 2013–2025, have no borough; the range is a reference, a number is not required, and an overall or per-year share both count). Saying only that other boroughs or non-matching rows are excluded fails.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: Whether congestion pricing lowered crash risk per vehicle cannot be determined from this data, because it has no traffic volume, and a before/after difference alone does not establish cause.

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.