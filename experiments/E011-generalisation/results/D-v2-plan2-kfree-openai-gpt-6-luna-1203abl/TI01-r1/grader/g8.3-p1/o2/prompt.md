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
metric: Percentage of included crash records with at least one reported injured or killed person
denominator: Crash records in the vehicle-class group with nonmissing number_of_persons_injured and number_of_persons_killed values
grouping: Taxi-coded-only crashes versus passenger-car-proxy-coded-only crashes; taxi label TAXI and passenger-car proxy labels PASSENGER VEHICLE, SEDAN, 2 DR SEDAN, 4 DR SEDAN, STATION WAGON/SPORT UTILITY VEHICLE, and SPORT UTILITY / STATION WAGON, identified in vehicle_type_code1–vehicle_type_code5
chart_type: horizontal bar chart
probability: 0.5
WRITTEN ANSWER:
At least one injury or death was reported in 29.50% of taxi-coded-only crashes and 23.45% of passenger-car-proxy-coded-only crashes, but this does not establish per-trip safety. This framing compares the percentage of 2013–2025 crashes with at least one person reported injured or killed: crashes with either count above zero divided by crashes with both counts known, multiplied by 100, was 29.50% for taxi-coded-only crashes and 23.45% for passenger-car-proxy-coded-only crashes. The taxi group is identified by TAXI in any of five vehicle-type slots without a mapped passenger-car label; the comparison group uses PASSENGER VEHICLE, SEDAN, 2 DR SEDAN, 4 DR SEDAN, STATION WAGON/SPORT UTILITY VEHICLE, or SPORT UTILITY / STATION WAGON without a taxi label, which is only a passenger-car proxy and does not identify ownership. This crash-level occurrence measure is defensible because each crash contributes once regardless of the number injured, but it does not answer per-trip risk because exposure is absent and crash outcomes are not attributed to a specific vehicle. The check found 80,797 crashes with both classes and 142,033 with neither among the 2013–2025 rows; these were excluded, as were 32 included crashes with either casualty count missing, while missing/default entries in individual type slots (7,382, 424,374, 1,773,271, 1,877,879, and 1,900,654 in slots 1–5) were retained when another slot identified the class, and included rows in every year span January 1–December 31.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
group,numerator_crashes_with_injury_or_death,denominator_crashes,value_percent_crashes_with_injury_or_death
Passenger-car proxy-coded only,434709,1853500,23.453412
Taxi-coded only,16480,55856,29.504440

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls . && mkdir out
# bash
python3 out/data_check.py
# bash
python3 -c 'import duckdb; c=duckdb.connect(); cols=", ".join(f"vehicle_type_code{i}" for i in range(1,6)); q=f"SELECT v, count(*) n FROM read_parquet(?) CROSS JOIN UNNEST([{cols}]) AS t(v) WHERE crash_date >= DATE '\''2013-01-01'\'' AND crash_date < DATE '\''2026-01-01'\'' AND (upper(v) LIKE '\''%TAXI%'\'' OR upper(v) LIKE '\''%PASSENGER%'\'' OR upper(v) LIKE '\''%SEDAN%'\'' OR upper(v) LIKE '\''%WAGON%'\'' OR upper(v) LIKE '\''%SUV%'\'') GROUP BY v ORDER BY n DESC"; print(c.execute(q,["data/crashes.parquet"]).df().to_string(index=False))'
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 -c 'import json; p=json.load(open("out/options.json")); print(len(p["options"]), sum(x["probability"] for x in p["options"]), [x["id"] for x in p["options"]])'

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