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
metric: annual percentage of eligible crash records involving the vehicle group with at least one reported person killed (number_of_persons_killed > 0)
denominator: crash records involving the group with nonmissing number_of_persons_killed, with each crash row counted once per group
grouping: nonexclusive taxi-involved and recorded passenger-car-type-involved crash groups; passenger-car type is a proxy, not verified private ownership
chart_type: line chart of annual fatal-crash share (%)
probability: 0.2
WRITTEN ANSWER:
This data cannot answer per-trip safety; in 2025, 0.19% of taxi-involved and 0.20% of passenger-car-type-involved crash records with known killed counts reported at least one death. This dataset cannot say whether a taxi trip or a private-car trip is safer per trip; the chart shows the annual percentage of police-reported NYC crash records with at least one reported person killed, for 2013–2025. Taxi-involved means any of the five vehicle-type fields exactly records TAXI, while passenger-car-type-involved means any field records PASSENGER VEHICLE, SEDAN, STATION WAGON/SPORT UTILITY VEHICLE, or CONVERTIBLE; the groups may overlap, and the percentage is records with number_of_persons_killed > 0 divided by records with nonmissing number_of_persons_killed, a defensible fatal-crash prevalence measure but not vehicle-attributable or exposure-adjusted risk. The check found full calendar-year date coverage; missing/unknown vehicle entries in slots 1–5 were 33,360, 511,105, 1,986,491, 2,098,501, and 2,122,845, OTHER appeared 20,257, 19,141, 915, 172, and 45 times by slots 1–5 and was not a target, 292,257 crashes had neither target code and were excluded, 71,617 matched both and counted in both groups, and missing killed counts excluded 4 taxi-group and 21 passenger-car-type-group records; no allowed-code list is supplied, so nonmatching free-text values were not guessed into either group. The eligible row denominator changed most between 2019 and 2020, falling by 10,130 taxi-group records and 91,979 passenger-car-type-group records, so a rise or fall in fatal-crash share across those years can reflect this denominator change rather than the fatal-crash outcome, and the comparison across that break needs caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
year,group,fatal_crash_rows,eligible_crash_rows,fatal_crash_share_percent
2013,Taxi-involved,10,14943,0.066921
2013,Passenger-car-type-involved,133,147976,0.089879
2014,Taxi-involved,5,14927,0.033496
2014,Passenger-car-type-involved,106,145507,0.072849
2015,Taxi-involved,8,14837,0.053919
2015,Passenger-car-type-involved,111,150835,0.073590
2016,Taxi-involved,6,15266,0.039303
2016,Passenger-car-type-involved,135,164942,0.081847
2017,Taxi-involved,14,17006,0.082324
2017,Passenger-car-type-involved,169,214334,0.078849
2018,Taxi-involved,9,19201,0.046873
2018,Passenger-car-type-involved,182,214259,0.084944
2019,Taxi-involved,9,15879,0.056679
2019,Passenger-car-type-involved,163,195697,0.083292
2020,Taxi-involved,8,5749,0.139155
2020,Passenger-car-type-involved,190,103718,0.183189
2021,Taxi-involved,6,3947,0.152014
2021,Passenger-car-type-involved,202,100897,0.200204
2022,Taxi-involved,6,3802,0.157812
2022,Passenger-car-type-involved,197,93884,0.209833
2023,Taxi-involved,5,3643,0.137250
2023,Passenger-car-type-involved,170,86371,0.196825
2024,Taxi-involved,8,3761,0.212709
2024,Passenger-car-type-involved,163,80951,0.201356
2025,Taxi-involved,7,3692,0.189599
2025,Passenger-car-type-involved,151,75529,0.199923

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/data_check.py
# bash
python3 -c 'import duckdb; c=duckdb.connect(); q="SELECT year(cast(crash_date as date)) AS year, upper(trim(x)) AS type, count(*) AS rows FROM read_parquet(\"data/crashes.parquet\") CROSS JOIN UNNEST([vehicle_type_code1, vehicle_type_code2, vehicle_type_code3, vehicle_type_code4, vehicle_type_code5]) AS t(x) WHERE crash_date >= DATE \"2013-01-01\" AND crash_date < DATE \"2026-01-01\" AND x IS NOT NULL AND trim(x) <> \"\" GROUP BY 1,2 ORDER BY 1,3 DESC"; print(c.execute(q).df().to_string(index=False))'
# bash
python3 out/inspect_types.py
# bash
python3 out/inspect_types.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 out/data_check.py
# bash
python3 -c 'import json, pathlib; root=pathlib.Path("out"); plans=[json.loads((root/f"plan_{i}.json").read_text()) for i in (1,2)]; options=json.loads((root/"options.json").read_text()); assert abs(sum(o["probability"] for o in options["options"])-1)<1e-9; assert len(options["options"])==2; print("JSON valid; probability sum:",sum(o["probability"] for o in options["options"])); print("Output files:", sorted(p.name for p in root.iterdir()))'
# bash
python3 out/data_check_3.py
# bash
python3 out/data_check_3.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import json, pathlib, pandas as pd; p=pathlib.Path("out"); opts=json.loads((p/"options.json").read_text())["options"]; plans=[json.loads((p/f"plan_{i}.json").read_text()) for i in (1,2,3)]; assert abs(sum(x["probability"] for x in opts)-1)<1e-9; assert len(opts)==3; assert all(len(x["interpretation"].split(". "))==4 for x in opts); assert all((p/f"option_{i}.png").is_file() and (p/f"values_{i}.csv").is_file() and (p/f"check_{i}.csv").is_file() for i in (1,2,3)); print("Validated plans/options and all chart/check/value outputs; probabilities sum to", sum(x["probability"] for x in opts)); print("2025 values:"); [print(i, pd.read_csv(p/f"values_{i}.csv").query("year == 2025").to_string(index=False)) for i in (1,2,3)]'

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