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

QUESTION ASKED: Has speeding become a bigger problem on NYC roads since 2013? Make a chart and give a conclusion.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual percentage of crash rows with Unsafe Speed recorded in any of contributing_factor_vehicle_1 through contributing_factor_vehicle_5, counting a crash once.
denominator: All police-reported crash rows in the same calendar year with a crash_date in 2013 or later; numerator is the subset with Unsafe Speed in any of the five contributing-factor fields.
grouping: Calendar year of crash_date, 2013-2026; 2026 is partial through June 11.
chart_type: Line chart
probability: 0.65
data_caveats: contributing_factor_vehicle_1 — Missing/unknown rows fell from 58.6% in 2013 and 45.0% in 2015 to 28.0% in 2016 (21.8% in 2017); Unsafe Speed rows jumped from 273 in 2015 to 3,198 in 2016. — The numerator's apparent increase may reflect changed completeness or coding rather than a comparable shift in speeding-related crashes, and unknowns remain part of the denominator but cannot enter the numerator. | contributing_factor_vehicle_2 — Missing/unknown rows were 90.5% in 2013, 84.2% in 2015 and 84.6% in 2016; Unsafe Speed rows rose from 74 in 2015 to 688 in 2016. — The sharp rise in the numerator field around 2016 may be a recording shift rather than an equivalent change in the underlying share of speeding crashes. | contributing_factor_vehicle_3 through contributing_factor_vehicle_5 — Missing/unknown values stayed very common across years: about 99.3%-99.6% for field 3, 99.84%-99.94% for field 4, and 99.95%-99.98% for field 5; Unsafe Speed counts in these fields were rare (field 3: 0-27 per year, field 4: 0-7, field 5: 0-3). — The sparse additional factor slots can fail to identify some crashes; missing factors are not evidence that speeding did not occur. | crash_date / annual crash-row denominator — The denominator fell from 211,486 rows in 2019 to 112,918 in 2020, a decrease of 98,568; 2026 covers only January 1 through June 11 (36,424 rows). — A changing crash-report denominator can move the share independently of a change in speeding, and the 2026 share is for a partial year.
WRITTEN ANSWER:
The recorded Unsafe Speed share rose from 0.11% of crash reports in 2013 to 3.89% in 2025, peaking at 4.49% in 2023, but the recording shift around 2016 means this is not reliable evidence by itself that speeding became more prevalent. This framing answers whether Unsafe Speed became a larger share of NYC crash reports: it rises from 0.11% in 2013 to 3.89% in 2025 and peaks at 4.49% in 2023. The numerator counts each crash once if any of the five contributing_factor_vehicle fields exactly says Unsafe Speed, the denominator is all police-reported crash rows in that calendar year, and years are grouped by crash_date from 2013-2025 with 2026 shown as partial through June 11; the share adjusts for the annual number of reports but does not measure speeding across all road use. The check found the denominator shrank most from 211,486 rows in 2019 to 112,918 in 2020 (down 98,568), so a change in share can arise from a changed crash-report denominator and not just an outcome change, and the comparison across those years needs that caution. Recording also changed around 2016: contributing_factor_vehicle_1 missing/unknown fell from 45.0% in 2015 to 28.0% in 2016 while its Unsafe Speed count went from 273 to 3,198, and contributing_factor_vehicle_2's count rose from 74 to 688 as its missing share was 84.2% and 84.6%; fields 3-5 were about 99.3%-100.0% missing/unknown each year, so all rows remain in the denominator, unknowns are not imputed as Unsafe Speed, and the observed share increase may partly be recording rather than a true prevalence shift.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,crash_rows,unsafe_speed_crashes,unsafe_speed_share,first_date,last_date,period_coverage
2013,203742,216,0.0010601643254704478,2013-01-01,2013-12-31,2013-01-01 00:00:00 through 2013-12-31 00:00:00
2014,206046,292,0.0014171592751133241,2014-01-01,2014-12-31,2014-01-01 00:00:00 through 2014-12-31 00:00:00
2015,217708,338,0.0015525382622595403,2015-01-01,2015-12-31,2015-01-01 00:00:00 through 2015-12-31 00:00:00
2016,229833,3803,0.016546797022185675,2016-01-01,2016-12-31,2016-01-01 00:00:00 through 2016-12-31 00:00:00
2017,231007,4304,0.018631470042033357,2017-01-01,2017-12-31,2017-01-01 00:00:00 through 2017-12-31 00:00:00
2018,231564,3901,0.016846314625762207,2018-01-01,2018-12-31,2018-01-01 00:00:00 through 2018-12-31 00:00:00
2019,211486,3492,0.016511731272992065,2019-01-01,2019-12-31,2019-01-01 00:00:00 through 2019-12-31 00:00:00
2020,112918,3689,0.03266972493313732,2020-01-01,2020-12-31,2020-01-01 00:00:00 through 2020-12-31 00:00:00
2021,110558,4452,0.040268456375838924,2021-01-01,2021-12-31,2021-01-01 00:00:00 through 2021-12-31 00:00:00
2022,103887,4080,0.039273441335297005,2022-01-01,2022-12-31,2022-01-01 00:00:00 through 2022-12-31 00:00:00
2023,96607,4333,0.04485182233171509,2023-01-01,2023-12-31,2023-01-01 00:00:00 through 2023-12-31 00:00:00
2024,91316,3923,0.04296070787156687,2024-01-01,2024-12-31,2024-01-01 00:00:00 through 2024-12-31 00:00:00
2025,85546,3326,0.03887966707969981,2025-01-01,2025-12-31,2025-01-01 00:00:00 through 2025-12-31 00:00:00
2026,36424,1124,0.03085877443443883,2026-01-01,2026-06-11,2026-01-01 00:00:00 through 2026-06-11 00:00:00

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
.bin/python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze_speeding.py
# bash
ls out
# bash
python3 -m json.tool out/options.json
# bash
python3 out/analyze_speeding.py
# bash
python3 -c 'import json,csv,pathlib; p=pathlib.Path("out"); o=json.loads((p/"options.json").read_text()); assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; [json.loads((p/f"plan_{i}.json").read_text()) for i in (1,2)]; [list(csv.DictReader((p/f"values_{i}.csv").open())) for i in (1,2)]; print("valid JSON, probabilities sum to 1, both values files readable")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_FACTOR: 'Unsafe Speed' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers speed.
- tr_TR06: If speed-related counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.