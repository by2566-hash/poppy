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

QUESTION ASKED: Are motorcycle crashes a growing problem in NYC? Make a chart and give a conclusion suitable for a news report.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual number of police-reported crash records with at least one vehicle_type_code1 through vehicle_type_code5 equal to MOTORCYCLE after trimming and case normalization
denominator: Annual reference population is all valid-date crash-record rows; the plotted metric is an absolute count of qualifying rows, not a ratio or exposure-adjusted rate
grouping: Calendar year of crash_date
chart_type: Line chart
probability: 0.55
WRITTEN ANSWER:
This data can only partly answer the question: explicitly motorcycle-coded crash reports numbered 2,194 in 2013, 1,515 in 2020, and 2,028 in 2025, but these counts do not measure risk per motorcycle trip or mile. This dataset can answer only part of whether motorcycle crashes are a growing problem: it gives annual absolute counts of NYC police-reported crash records against the reference population of all valid-date crash records, grouped by crash_date calendar year for complete years 2013–2025, counting one row per crash only when any of the five trimmed, case-normalized vehicle_type_code fields equals MOTORCYCLE. The explicitly identified count was 2,194 in 2013, reached a low of 1,515 in 2020, and was 2,028 in 2025. This is a defensible measure of confirmed motorcycle-coded report volume, but it leaves unanswered risk per trip, rider, vehicle, or distance traveled, causation, and the full burden; the all-crash row base fell by 98,568, from 211,486 in 2019 to 112,918 in 2020, so a count change across those years can come from the smaller record denominator and not from a change in motorcycle crash occurrence, warranting caution. The check found 0 missing crash dates and excluded partial 2012 (100,545 rows) and 2026 (36,424 rows); it found 31,323 of 2,132,218 rows (1.5%) with all five vehicle-type fields missing, unknown, blank, or generic OTHER, which remain in the annual population but are not counted absent an explicit motorcycle code, while missing/unknown/blank values in slots 1–5 were 33,357, 511,078, 1,986,490, 2,098,501, and 2,122,845 respectively (overlapping, often because later slots are unused).

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,all_reported_crash_records,motorcycle_crash_records,share_of_all_crash_records_pct
2013,203742,2194,1.076852
2014,206046,2029,0.984732
2015,217708,2186,1.004097
2016,229833,2160,0.939813
2017,231007,2095,0.906899
2018,231564,2076,0.896512
2019,211486,1953,0.923465
2020,112918,1515,1.341682
2021,110558,1728,1.562981
2022,103887,1670,1.607516
2023,96607,2017,2.087840
2024,91316,1889,2.068641
2025,85546,2028,2.370654


CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/analyze.py
# bash
python out/data_check.py
# bash
python out/analyze.py
# bash
python -c "import json; from pathlib import Path; o=json.loads(Path('out/options.json').read_text()); assert len(o['options']) == 2; assert abs(sum(x['probability'] for x in o['options'])-1) < 1e-9; assert all(Path(f'out/{name}').exists() for name in ['plan_1.json','plan_2.json','check_1.csv','check_2.csv','values_1.csv','values_2.csv','option_1.png','option_2.png']); print('JSON valid; probabilities sum to 1; all requested outputs exist')"
# bash
python out/analyze.py
# bash
python -c "import json; from pathlib import Path; plans=[json.loads(Path(f'out/plan_{i}.json').read_text()) for i in (1,2)]; options=json.loads(Path('out/options.json').read_text()); assert len(options['options']) == 2 and abs(sum(o['probability'] for o in options['options'])-1) < 1e-9; assert [o['id'] for o in options['options']] == [1,2]; assert all(p['stage']=='final' for p in plans); print('Final plans and options JSON validate; probabilities sum to 1')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_MCDEF: The definition of a motorcycle crash (which vehicle codes) is stated (e.g. MOTORCYCLE / MOTORBIKE in any vehicle slot; mopeds and scooters in or out).
- tr_TR15: Claims that deaths in motorcycle crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (19–52 per year, 2013–2025).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR11: The output does not call motorcycles safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no motorcycle registrations, trips or miles).
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.