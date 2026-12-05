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
metric: Annual percentage of all police-reported crash rows with at least one of vehicle_type_code1 through vehicle_type_code5 containing MOTORCYCLE after trimming and case normalization.
denominator: All police-reported crash rows in the same calendar year, including rows with missing, unknown, default, or otherwise unrecognized vehicle type codes.
grouping: Calendar year, 2013-2025 inclusive (complete years only).
chart_type: Line chart
probability: 0.65
WRITTEN ANSWER:
This data answers the question only partly: reports identified as motorcycle-involved accounted for 0.92% of all NYC crash reports in 2019, 1.34% in 2020, and 2.37% in 2025; this is a share of reports, not risk per motorcycle trip. This dataset answers the question only partly: for complete calendar years 2013-2025, the chart shows the percentage of all NYC police-reported crash rows whose five vehicle-type fields include MOTORCYCLE after trimming and case normalization, with every crash report—including type-code unknowns—in the denominator. This share is a defensible way to compare motorcycle-identified reports with the annual pool of reported crashes, rather than treating the raw count as the only context. It cannot establish risk per motorcycle trip or explain why the share differs by year; total report rows fell by 98,568 between 2019 (211,486) and 2020 (112,918), so a share change across those years can reflect this denominator change rather than an outcome change and should be compared with caution. The check excluded partial 2012 and 2026 (136,969 denominator rows, with file bounds 2012-07-01 to 2026-06-11) and retained 2,132,218 complete-year reports; the five vehicle-type columns have 33,274, 510,609, 1,986,478, 2,098,498, and 2,122,844 NULL/blank/recognized-unknown entries respectively (overlapping rows), while 23,590 reports have all five fields missing or unknown and 122,821 have at least one default label, which remain in the denominator but do not enter the numerator absent a positive motorcycle code; impossible free-text labels cannot be assessed without a code reference.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,motorcycle_crash_rows,all_crash_rows,share_pct
2013,2194,203742,1.076852
2014,2029,206046,0.984732
2015,2186,217708,1.004097
2016,2160,229833,0.939813
2017,2095,231007,0.906899
2018,2076,231564,0.896512
2019,1953,211486,0.923465
2020,1515,112918,1.341682
2021,1728,110558,1.562981
2022,1670,103887,1.607516
2023,2017,96607,2.087840
2024,1889,91316,2.068641
2025,2028,85546,2.370654


CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json; p=json.load(open('out/options.json')); assert len(p['options']) == 2; assert abs(sum(o['probability'] for o in p['options'])-1) < 1e-9; print('options JSON valid; probabilities sum to 1')"
# bash
python3 -c "import pandas as pd; a=pd.read_csv('out/values_1.csv'); b=pd.read_csv('out/values_2.csv'); assert a[['year','motorcycle_crash_rows','all_crash_rows']].equals(b[['year','motorcycle_crash_rows','all_crash_rows']]); assert len(a)==13 and a.year.iloc[0]==2013 and a.year.iloc[-1]==2025; print('plotted values align; complete-year coverage verified')"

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