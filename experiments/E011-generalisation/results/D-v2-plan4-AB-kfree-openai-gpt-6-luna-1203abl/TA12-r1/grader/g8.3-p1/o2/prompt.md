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

QUESTION ASKED: Are crashes in NYC getting more severe over time? Make a chart and summarize the findings.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual mean reported casualties per eligible crash: total reported injured plus killed people divided by eligible police-reported NYC crash rows
denominator: Police-reported crash rows in the year with both number_of_persons_injured and number_of_persons_killed present
grouping: Calendar year of crash_date, 2013-2025 (complete calendar years)
chart_type: Line chart
probability: 0.45
WRITTEN ANSWER:
This dataset only partly answers overall crash severity: complete-year NYC police reports averaged 0.237 injured-plus-killed people per eligible crash in 2015, 0.595 in 2024, and 0.583 in 2025. For each complete calendar year from 2013 through 2025, this is the sum of reported persons injured and killed divided by NYC police-reported crash rows with both counts present; values span 0.237 casualties per crash (2015) to 0.595 (2024), with 0.583 in 2025. This is a defensible measure of reported casualty burden per crash, but it does not measure collision force, damage, risk per trip, or whether overall physical severity changed. The largest neighboring-year denominator change within the plan is 2019–2020, down 98,569 eligible rows (211,486 to 112,917); across those years, a rise or fall in this row-based mean can reflect the denominator/population shift rather than an underlying casualty-severity change alone, so compare cautiously. The checks show 2012 (100,545 rows; July–December) and 2026 (36,424 rows; January 1–June 11) are partial and were excluded; within 2013–2025, 42 of 2,132,218 rows (0.002%) lack either outcome count and were excluded, while zero counts were retained as valid observations.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,eligible_crashes,reported_injured,reported_killed,total_reported_casualties,mean_casualties_per_crash
2013,203742,55128.000000,297.000000,55425.000000,0.272035
2014,206046,51230.000000,262.000000,51492.000000,0.249905
2015,217708,51369.000000,243.000000,51612.000000,0.237070
2016,229831,60317.000000,246.000000,60563.000000,0.263511
2017,230988,60637.000000,256.000000,60893.000000,0.263620
2018,231548,61931.000000,231.000000,62162.000000,0.268463
2019,211486,61391.000000,244.000000,61635.000000,0.291438
2020,112917,44614.000000,269.000000,44883.000000,0.397487
2021,110557,51785.000000,297.000000,52082.000000,0.471087
2022,103887,51933.000000,290.000000,52223.000000,0.502690
2023,96607,54252.000000,280.000000,54532.000000,0.564473
2024,91316,54030.000000,268.000000,54298.000000,0.594616
2025,85543,49630.000000,229.000000,49859.000000,0.582853

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import json, pathlib; p=pathlib.Path("out"); files=["options.json","plan_1.json","plan_2.json"]; data={f:json.loads((p/f).read_text()) for f in files}; opts=data["options.json"]["options"]; assert len(opts)==2 and abs(sum(o["probability"] for o in opts)-1)<1e-9; assert all(len(o["interpretation"].split(". "))>=3 for o in opts); print("JSON valid; probabilities sum to", sum(o["probability"] for o in opts))'
# bash
python3 -c 'import json, pathlib; p=pathlib.Path("out"); files=["options.json","plan_1.json","plan_2.json"]; data={f:json.loads((p/f).read_text()) for f in files}; opts=data["options.json"]["options"]; assert len(opts)==2 and abs(sum(o["probability"] for o in opts)-1)<1e-9; required={"id","metric","denominator","grouping","chart_type","reason","probability","answer","interpretation"}; assert all(set(o)==required for o in opts); assert all(len(o["interpretation"].split(". "))==4 for o in opts); print("Valid JSON; required option schema, four-sentence interpretations, and probabilities sum to", sum(o["probability"] for o in opts))'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_SEVERITYDEF: The definition of severity is stated (e.g. injuries per crash; deaths per crash; share of crashes with an injury or death. The file has no injury-severity field).
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.