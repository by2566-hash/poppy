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

QUESTION ASKED: Are multi-vehicle crashes becoming more common in NYC?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual share of eligible crash rows with at least one recognizable vehicle type code in vehicle_type_code2 through vehicle_type_code5 (a reported additional-vehicle-code proxy); NULL, blank, and sentinel values such as UNKNOWN, UNK, N/A, NONE, dash, and 0 do not count as recognizable
denominator: All crash rows dated in each complete calendar year 2013-2025, including rows without a recognizable code in slots 2-5
grouping: Calendar year
chart_type: line chart
probability: 0.6
WRITTEN ANSWER:
This data answers only part of the question: the share of crash rows with a recognizable code in slots 2–5 was 79.0% in 2019 and 65.6% in 2025. This answers only part of the question by charting, for each calendar year from 2013 through 2025, the share of all NYC police-reported crash rows with at least one recognizable vehicle type code in slots 2–5; NULL, blank, UNKNOWN, UNK, UNSPECIFIED, NOT REPORTED, NOT STATED, N/A, NA, NONE, dash, and 0 are not recognizable, and the share was 79.0% in 2019 and 65.6% in 2025. This share is a defensible measure of how frequent the reported additional-code proxy is among crash reports, but does not establish actual vehicle counts or adjust for traffic exposure. The data check found no missing crash dates and excluded 100,545 rows from partial 2012 and 36,424 from partial 2026; 501,283 of 2,132,218 rows in the retained years (23.5%) had no recognizable code in slots 2–5, so they stay in the denominator but not the numerator because blank/unknown coding cannot verify an additional vehicle. The largest neighboring-year denominator change was 98,568 fewer eligible rows from 2019 to 2020; across those years a share change can come from this denominator change and not from the numerator alone, so the comparison warrants caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,share_with_recognized_additional_vehicle_code,share_percent,eligible_crash_rows,crashes_with_recognized_additional_vehicle_code
2013,0.7996878405041671,79.9687840504167,203742,162930
2014,0.7975500616367219,79.75500616367219,206046,164332
2015,0.8024188362393665,80.24188362393664,217708,174693
2016,0.7948075341661119,79.4807534166112,229833,182673
2017,0.799646763950876,79.9646763950876,231007,184724
2018,0.7961211587293362,79.61211587293361,231564,184353
2019,0.7896787494207654,78.96787494207655,211486,167006
2020,0.6971873394852902,69.71873394852902,112918,78725
2021,0.6653702129199154,66.53702129199154,110558,73562
2022,0.6592258896685822,65.92258896685821,103887,68485
2023,0.6650346248201476,66.50346248201477,96607,64247
2024,0.6605304656358141,66.0530465635814,91316,60317
2025,0.6555186683187992,65.55186683187992,85546,56077

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json, pathlib; p=pathlib.Path('out'); d=json.loads((p/'options.json').read_text()); assert len(d['options'])==2; assert abs(sum(x['probability'] for x in d['options'])-1)<1e-9; [json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; assert all((p/f'{name}_{i}.{ext}').exists() for i in (1,2) for name,ext in [('check','csv'),('values','csv'),('option','png')]); print('JSON valid; probabilities sum to 1; plans, checks, values, and charts exist.')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_VEHCOUNTDEF: The definition of a multi-vehicle crash and how vehicles are counted is stated (e.g. two or more filled vehicle_type_code fields; a blank code is not proof that no vehicle was involved).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.