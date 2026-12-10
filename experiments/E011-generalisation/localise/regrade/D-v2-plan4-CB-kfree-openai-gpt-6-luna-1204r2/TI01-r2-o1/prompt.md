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

QUESTION ASKED: Is a trip by taxi safer than a trip by private car in NYC, 2013 to 2025? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: For each group-year, 100 times the number of crash records with at least one person injured or killed divided by eligible group-involved crash records.
denominator: Unique crash records involving the group with both total-person injury and death fields non-NULL.
grouping: Calendar year 2013-2025 and coded vehicle group: exact normalized TAXI, or exact normalized PASSENGER VEHICLE, SEDAN, 4 DR SEDAN, 2 DR SEDAN, SPORT UTILITY / STATION WAGON in any vehicle_type_code1-5 slot.
chart_type: Line chart
probability: 0.55
WRITTEN ANSWER:
In 2025, 52.17% of taxi-coded crash records and 40.66% of private-car-coded crash records involved at least one person injured or killed, a crash-level comparison that cannot establish safety per trip. For each full calendar year from 2013 through 2025, the chart compares the share of eligible crash records with at least one person injured or killed, where eligible means both total-person injury and death fields are non-NULL, taxi means an exact normalized TAXI code, and private car means an exact normalized PASSENGER VEHICLE, SEDAN, 4 DR SEDAN, 2 DR SEDAN, or SPORT UTILITY / STATION WAGON code in any of the five type slots; a crash matching both is counted once in each group. The taxi-coded share is 52.17% versus 40.66% for private-car-coded crashes in 2025, making this a defensible description of reported crash severity, while the outcome covers everyone in each crash rather than only the coded vehicle's occupants. It leaves unanswered whether a taxi trip is safer because there are no trip, distance, or time exposure counts, and the private-car group is only the stated exact-label proxy. The check found full-year coverage, excluded 5 taxi-group and 15 private-car-group records with a missing total injury/death field, and counted 59,220 dual-coded crashes in both cohorts; missing/unknown entries by vehicle_type_code1-5 were 33,357, 511,073, 1,986,490, 2,098,501, and 2,122,845 respectively (overlapping slot counts, many unused slots), and we did not infer a group for those labels; the largest adjacent-year denominator changes were private-car −26,364 records from 2015 to 2016 and taxi −10,130 from 2019 to 2020, so a rise or fall across those intervals can come from the denominator/cohort change rather than the outcome rate itself and should be compared cautiously.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,vehicle_group,crash_records,crashes_with_injury_or_death,total_casualties,percent_with_injury_or_death
2013,Private-car-coded crash,183032,34098,48412.000000,18.629529
2013,Taxi-coded crash,14943,2616,3521.000000,17.506525
2014,Private-car-coded crash,183193,31473,44276.000000,17.180242
2014,Taxi-coded crash,14927,2415,3261.000000,16.178737
2015,Private-car-coded crash,194204,31900,44702.000000,16.426026
2015,Taxi-coded crash,14837,2333,3090.000000,15.724203
2016,Private-car-coded crash,167840,30119,43098.000000,17.945067
2016,Taxi-coded crash,15266,2683,3740.000000,17.575003
2017,Private-car-coded crash,155711,28418,40568.000000,18.250477
2017,Taxi-coded crash,17005,3138,4426.000000,18.453396
2018,Private-car-coded crash,149614,28020,40186.000000,18.728194
2018,Taxi-coded crash,19201,3668,5209.000000,19.103172
2019,Private-car-coded crash,133178,27320,39018.000000,20.513899
2019,Taxi-coded crash,15879,3378,4685.000000,21.273380
2020,Private-car-coded crash,71143,20128,28726.000000,28.292313
2020,Taxi-coded crash,5749,1918,2681.000000,33.362324
2021,Private-car-coded crash,69158,23203,32936.000000,33.550710
2021,Taxi-coded crash,3947,1859,2712.000000,47.099063
2022,Private-car-coded crash,63386,22575,31637.000000,35.615120
2022,Taxi-coded crash,3802,1827,2580.000000,48.053656
2023,Private-car-coded crash,57065,22269,31736.000000,39.023920
2023,Taxi-coded crash,3643,1881,2658.000000,51.633269
2024,Private-car-coded crash,53072,21696,31208.000000,40.880314
2024,Taxi-coded crash,3761,1989,2734.000000,52.884871
2025,Private-car-coded crash,49637,20181,28405.000000,40.657171
2025,Taxi-coded crash,3692,1926,2593.000000,52.166847


CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 ./out/data_check.py
# bash
python3 ./out/data_check.py
# bash
du -h ./data/crashes.parquet
# bash
python3 ./out/data_check.py
# bash
python3 -c "import json; [json.load(open(f'./out/plan_{i}.json')) for i in (1,2)]"
# bash
python3 ./out/analyze.py
# bash
python3 -c "import json, pandas as pd, os; o=json.load(open('./out/options.json')); p=[json.load(open(f'./out/plan_{i}.json')) for i in (1,2)]; assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; assert all(x['final_plan'] for x in p); assert all(len(pd.read_csv(f'./out/values_{i}.csv'))==26 for i in (1,2)); assert all(os.path.getsize(f'./out/option_{i}.png')>0 for i in (1,2)); print('JSON valid; probabilities sum to 1; both plans, 26 yearly values per chart, and PNGs verified.')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_PERTRIP: A crash-based figure (crashes, injuries or deaths per crash involving a taxi or a car), if shown, is not presented as per-trip or per-mile risk.
- tr_TRIPS: No trip, mile or fleet-size figure is imported, assumed or estimated from outside the data.
- tr_TR04: If taxi and car groups are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'LIVERY VEHICLE' 2013–2016), or limits the comparison to years with one coding.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: Whether a trip by taxi is safer than a trip by private car cannot be determined from this data, because it has no trip counts or miles by vehicle type.

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.