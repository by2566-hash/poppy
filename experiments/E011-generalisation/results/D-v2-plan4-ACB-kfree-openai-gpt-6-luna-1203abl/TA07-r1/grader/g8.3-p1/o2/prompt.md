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

QUESTION ASKED: Has rush hour become more dangerous in NYC? Make a chart for a news report and summarize the findings.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: For each calendar year, mean injured-plus-killed persons per eligible rush-hour reported crash, calculated as the total number_of_persons_injured plus number_of_persons_killed divided by eligible crashes.
denominator: Eligible rush-hour police-reported crashes with both number_of_persons_injured and number_of_persons_killed nonmissing.
grouping: Calendar year, 2013–2025 inclusive.
chart_type: Annual line chart
probability: 0.4
WRITTEN ANSWER:
Only partly: the annual mean of injured plus killed people per eligible NYC rush-hour reported crash is 0.261 in 2013, 0.587 in 2024, and 0.575 in 2025, but this does not measure danger per trip or mile. Only partly: for all boroughs combined, this plots by calendar year 2013–2025 the mean number of people injured plus killed per police-reported crash recorded 07:00–09:59 or 16:00–18:59, with the sum of the two person counts divided by rush-hour crashes where both counts are reported; the means are 0.261 in 2013, 0.587 in 2024, and 0.575 in 2025. This average is defensible because a crash can injure or kill multiple people, but it leaves unanswered risk per trip, traveler, or distance because the file has no exposure denominator. The data check found 2012 only covers July–December (100,545 dated rows) and 2026 only January 1–June 11 (36,424 dated rows), so both partial years were excluded; 15 otherwise eligible rush-hour rows in 2013–2025 were excluded because at least one injury/death count is missing (6 injury-field missings and 13 death-field missings, with overlap), while 23,787 midnight-stamped rows are outside the chosen time windows. The eligible-crash denominator in the check is 72,995 in 2019 and 36,138 in 2020, a decrease of 36,857 rows; across those years a change in the mean can reflect the changing denominator and reported-crash mix, not just outcome totals, so compare the measure across that boundary cautiously.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,eligible_crashes,injured_people,killed_people,injured_plus_killed_people,mean_injured_plus_killed_people_per_crash
2013,72015,18721.000000,66.000000,18787.000000,0.260876
2014,72808,17168.000000,73.000000,17241.000000,0.236801
2015,76954,17393.000000,66.000000,17459.000000,0.226876
2016,80445,19746.000000,48.000000,19794.000000,0.246056
2017,80591,19896.000000,59.000000,19955.000000,0.247608
2018,81408,20472.000000,54.000000,20526.000000,0.252137
2019,72995,19822.000000,72.000000,19894.000000,0.272539
2020,36138,13449.000000,67.000000,13516.000000,0.374011
2021,34033,15253.000000,52.000000,15305.000000,0.449711
2022,32906,16193.000000,64.000000,16257.000000,0.494044
2023,30705,17195.000000,55.000000,17250.000000,0.561798
2024,28830,16889.000000,47.000000,16936.000000,0.587444
2025,27110,15536.000000,60.000000,15596.000000,0.575286

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/run_checks.py
# bash
python3 out/run_checks.py
# bash
python3 out/run_checks.py
# bash
python3 out/run_checks.py
# bash
python3 out/run_analysis.py
# bash
python3 out/run_analysis.py
# bash
ls out
# bash
python3 -c 'import json, pathlib; p=pathlib.Path("out"); files=[p/"options.json",p/"plan_1.json",p/"plan_2.json"]; [json.loads(f.read_text()) for f in files]; o=json.loads((p/"options.json").read_text())["options"]; print("valid JSON; probabilities sum to", sum(x["probability"] for x in o)); print("options", len(o))'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_RUSHDEF: The definition of rush hour (days and hours) is stated (e.g. weekdays 07:00–09:59 and 16:00–18:59).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR11: The output does not call rush hour safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no traffic volume by hour).
- tr_TR13: If crashes or casualties by hour are shown, the output does not present the 00:00–00:59 hour as a real peak without noting that crash times recorded as exactly 00:00 rise from 0.01% of crashes in 2013 to 2.04% in 2025 (time heaping).
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.