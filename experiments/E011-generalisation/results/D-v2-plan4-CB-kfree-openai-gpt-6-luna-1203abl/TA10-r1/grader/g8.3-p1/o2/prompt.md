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
metric: Annual share of police-reported crash rows with at least one of vehicle_type_code1–vehicle_type_code5 exactly equal to MOTORCYCLE after trimming whitespace and converting to uppercase, expressed per 1,000 crash rows; each numerator row is counted at most once.
denominator: All police-reported crash rows in that calendar year; numerator divided by denominator and multiplied by 1,000.
grouping: Calendar year of crash_date, 2013–2025 inclusive.
chart_type: Line chart
probability: 0.55
WRITTEN ANSWER:
Motorcycle-coded crashes rose from 10.77 to 23.71 per 1,000 reported crashes between 2013 and 2025, more than doubling their share, though the shrinking overall crash denominator contributes to that increase. This framing answers whether motorcycle-coded crashes became a larger share of police-reported NYC crashes: for complete calendar years 2013–2025, it counts a row once when any of the five vehicle-type fields equals MOTORCYCLE after trimming and uppercasing, divides by all crash rows in that year, and reports the result per 1,000. The plotted share rises from 10.77 per 1,000 in 2013 to 23.71 in 2025, a defensible measure of relative prevalence, but it does not establish motorcycle-trip risk, severity, causation, or a rise in absolute crash counts. The largest neighboring-year denominator change was a drop of 98,568 rows from 2019 to 2020; over those years the share rose from 9.23 to 13.42 per 1,000 even as motorcycle-coded rows fell from 1,953 to 1,515, so that increase can come from the denominator change rather than more motorcycle crashes and should be compared cautiously. The check found 2012 covered only July–December (100,545 rows) and 2026 only January 1–June 11 (36,424 rows), so both partial years were excluded; among included years, 23,611 rows (about 1.1%) had all vehicle-type slots unavailable and 89,352 (about 4.2%) had at least one unknown-default sentinel, and all rows were kept in the denominator while only explicit motorcycle codes entered the numerator, allowing coding gaps to understate the share.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,motorcycle_coded_crashes,total_crash_rows,motorcycle_crashes_per_1000_crash_rows
2013,2194,203742,10.768521
2014,2029,206046,9.847316
2015,2186,217708,10.040972
2016,2160,229833,9.398128
2017,2095,231007,9.068989
2018,2076,231564,8.965124
2019,1953,211486,9.234654
2020,1515,112918,13.416816
2021,1728,110558,15.629805
2022,1670,103887,16.075159
2023,2017,96607,20.878404
2024,1889,91316,20.686408
2025,2028,85546,23.706544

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
python3 out/data_check.py
# bash
python3 -m py_compile out/data_check.py out/analyze.py && python3 -c 'import json; from pathlib import Path; p=Path("out"); opts=json.loads((p/"options.json").read_text())["options"]; plans=[json.loads((p/f"plan_{i}.json").read_text()) for i in (1,2)]; assert len(opts)==2 and abs(sum(x["probability"] for x in opts)-1)<1e-9; assert all(x["stage"]=="final plan" for x in plans); assert all((p/f"option_{i}.png").is_file() and (p/f"values_{i}.csv").is_file() and (p/f"check_{i}.csv").is_file() for i in (1,2)); print("JSON, plans, probabilities, charts, and CSV outputs validated.")'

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