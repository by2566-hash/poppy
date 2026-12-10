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

QUESTION ASKED: Are SUVs more dangerous than regular cars in NYC crashes? Compare them with a chart.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual mean number of people injured plus people killed per qualifying crash record
denominator: Qualifying crash rows listing the category with both total injury and death fields present; each row is counted once per category and may belong to both
grouping: Calendar year (2013-2025) and listed vehicle category: SUV/sport utility versus regular passenger car
chart_type: Two-series line chart
probability: 0.45
WRITTEN ANSWER:
This dataset answers only part of whether SUVs are more dangerous: in 2025, SUV-listed crashes averaged 0.5925 injured or killed people per crash versus 0.5723 for regular-car-listed crashes, a crash-level comparison rather than vehicle-specific danger. This answers only part of the question: it compares the annual mean number of people injured plus people killed per police-reported NYC crash row, where SUV means SUV/sport-utility wording and regular car means sedan, coupe, hatchback, passenger-vehicle, or passenger-car wording in any of vehicle_type_code1-5, for complete calendar years 2013-2025. In 2025, the mean was 0.5925 for SUV-listed crashes and 0.5723 for regular-car-listed crashes; the denominator is matching crash rows with both total outcome fields present, and crashes listing both categories are counted in both. The largest adjacent-year denominator change was a decrease of 62,035 regular-car-listed rows from 133,178 in 2019 to 71,143 in 2020, so a change in the mean across those years can come from the changed denominator/sample composition and not from the outcome alone; compare with caution. This does not estimate risk per vehicle, trip, or mile or attribute all crash casualties to one vehicle: 197,880 (9.28%) of 2,132,218 valid-date rows in 2013-2025 had neither target type and were excluded, 29 target-listed rows with missing outcomes (14 injured-field and 25 killed-field missing) were excluded, and partial 2012 (July-December) and 2026 (January-June) were omitted; blank later type slots were retained when another slot identified a category, and 439,505 dual-listed rows were counted in both groups.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,vehicle_category,crash_rows,total_casualties,mean_casualties_per_crash
2013,Regular-car-listed,147965,39447,0.26659683033149734
2013,SUV-listed,70449,18865,0.2677823673863362
2014,Regular-car-listed,145489,35404,0.24334485768683542
2014,SUV-listed,74155,18291,0.24665902501517092
2015,Regular-car-listed,150815,34979,0.23193316314690182
2015,SUV-listed,83838,19664,0.23454757985638972
2016,Regular-car-listed,158900,41311,0.25998112020138453
2016,SUV-listed,103061,27102,0.2629704737970716
2017,Regular-car-listed,155711,40568,0.26053393787208357
2017,SUV-listed,115121,29945,0.2601176153786016
2018,Regular-car-listed,149615,40186,0.2685960632289543
2018,SUV-listed,122089,32337,0.2648641564760134
2019,Regular-car-listed,133178,39018,0.2929763174097824
2019,SUV-listed,116087,33049,0.28469165367353794
2020,Regular-car-listed,71143,28726,0.4037783056660529
2020,SUV-listed,57058,22577,0.3956850923621578
2021,Regular-car-listed,69158,32936,0.47624280632753985
2021,SUV-listed,53253,25652,0.48170056147071527
2022,Regular-car-listed,63386,31637,0.4991165241535986
2022,SUV-listed,48918,24997,0.5109979966474508
2023,Regular-car-listed,57065,31736,0.556137737667572
2023,SUV-listed,44905,26023,0.5795123037523661
2024,Regular-car-listed,53072,31208,0.5880313536328007
2024,SUV-listed,41779,25417,0.6083678403025443
2025,Regular-car-listed,49637,28405,0.572254568164877
2025,SUV-listed,37966,22495,0.5925038192066586

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
pwd && ls && ls data
# bash
ls
# bash
python3 out/run_checks.py
# bash
python3 out/run_checks.py
# bash
python3 out/analyze.py
# bash
python3 out/run_checks.py
# bash
python3 -c 'import json, pandas as pd, pathlib; d=json.load(open("out/options.json")); assert abs(sum(x["probability"] for x in d["options"])-1)<1e-9; assert len(d["options"])==2; [json.load(open(f"out/plan_{i}.json")) for i in (1,2)]; [pd.read_csv(f"out/values_{i}.csv") for i in (1,2)]; assert all(pathlib.Path(f"out/option_{i}.png").is_file() for i in (1,2)); print("JSON, plans, values, charts, and probabilities validated")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR04: If SUV and car groups are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'SPORT UTILITY / STATION WAGON' 2013–2016, 'STATION WAGON/SPORT UTILITY VEHICLE' from 2016), or limits the comparison to years with one coding.
- tr_ATTRIB: Harm in crashes involving SUVs or cars is described as harm in crashes that involve that vehicle type (any vehicle in the crash; crashes involving both types count in both groups), not as harm caused by that vehicle type.
- tr_TR11: The output does not call SUVs or cars safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no fleet size, trips or miles by vehicle type).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.