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
metric: Annual number of distinct police-reported NYC crash records with at least one vehicle_type_code1..vehicle_type_code5 value containing MOTORCYCLE or MOTORBIKE, case-insensitively.
denominator: None; absolute crash-record count.
grouping: Calendar year of crash_date, 2013-2025.
chart_type: Line chart
probability: 0.55
WRITTEN ANSWER:
Explicitly motorcycle/motorbike-coded crashes did not rise overall: the count fell from 2,195 in 2013 to 2,082 in 2025 (about 5%), despite a rebound after the 2020 low. This framing counts each police-reported crash once when any vehicle-type slot contains MOTORCYCLE or MOTORBIKE (case-insensitive), groups by calendar year, and uses the date-bound-complete years 2013-2025; moped and scooter labels are excluded because the data records them as distinct vehicle categories. The count stayed near 2,000 a year, falling from 2,195 in 2013 to 2,082 in 2025 after a 2020 trough, so it answers whether the recorded absolute crash burden grew, but not crash risk per rider/mile, motorcycle exposure, or injury severity. The checks show 2012 is partial (100,545 records from July 1) and 2026 is partial (36,424 through June 11), so both are excluded; no records lacked crash_date. In 2013-2025, 122,605 records had an unknown/other vehicle label but no explicit motorcycle/motorbike label, and separately 31,323 records had no usable type label in any slot; these are retained in the year population but not counted as positive motorcycle records, and the slot-level NULL/empty/unknown checks (33,356; 511,068; 1,986,490; 2,098,501; and 2,122,845 for fields 1-5) are disclosed rather than used to drop crashes because later slots are often unused.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,motorcycle_crash_records
2013,2195
2014,2029
2015,2186
2016,2267
2017,2209
2018,2184
2019,2072
2020,1684
2021,1951
2022,1842
2023,2177
2024,2050
2025,2082

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
./.bin/python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analysis.py
# bash
python3 out/analysis.py
# bash
python3 out/analysis.py
# bash
python3 -c "import json; from pathlib import Path; p=Path('out/options.json'); d=json.loads(p.read_text()); assert len(d['options']) == 2; assert abs(sum(x['probability'] for x in d['options'])-1) < 1e-9; print('valid JSON; 2 options; probabilities sum to', sum(x['probability'] for x in d['options']))"
# bash
python3 -c "import json; from pathlib import Path; root=Path('out'); [json.loads((root/name).read_text()) for name in ('plan_1.json','plan_2.json','options.json')]; options=json.loads((root/'options.json').read_text())['options']; assert abs(sum(o['probability'] for o in options)-1)<1e-9; assert len(options)==2; assert all(len(o['interpretation'].split('. ')) >= 4 for o in options); print('plan files and options.json parse; options count and probability sum verified')"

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