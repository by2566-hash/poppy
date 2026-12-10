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
metric: annual reported persons injured per 100 eligible crash records involving the vehicle group
denominator: eligible crash records involving the group with nonmissing number_of_persons_injured, counted once per group (the injury sum is divided by this count and multiplied by 100)
grouping: nonexclusive taxi-involved and recorded passenger-car-type-involved crash groups; passenger-car type is a proxy, not verified private ownership
chart_type: line chart of reported persons injured per 100 crash records
probability: 0.3
WRITTEN ANSWER:
This data cannot answer per-trip safety; in 2025, the records averaged 70.0 reported injured people per 100 taxi-involved crash records and 56.4 per 100 passenger-car-type-involved crash records. This dataset cannot say whether a taxi trip or a private-car trip is safer per trip; the chart shows the annual total of reported persons injured per 100 police-reported NYC crash records, for 2013–2025. Taxi-involved means any of the five vehicle-type fields exactly records TAXI, while passenger-car-type-involved means any field records PASSENGER VEHICLE, SEDAN, STATION WAGON/SPORT UTILITY VEHICLE, or CONVERTIBLE; groups may overlap, and the measure sums all people reported injured in those records then divides by records with nonmissing number_of_persons_injured, so it describes crash-record injury burden rather than injuries attributable to one vehicle or exposure-adjusted risk. The check found full calendar-year date coverage; missing/unknown vehicle entries in slots 1–5 were 33,360, 511,105, 1,986,491, 2,098,501, and 2,122,845 (blanks in optional slots did not by themselves exclude a record), OTHER appeared 20,257, 19,141, 915, 172, and 45 times by slots 1–5 and was not treated as a target, 292,257 crashes had neither target code and were excluded, 71,617 matched both and were counted in both, and missing injury counts excluded 2 taxi-group and 13 passenger-car-type-group records; no allowed-code list is supplied, so nonmatching free-text values were not guessed into either group. The eligible row denominator changed most between 2019 and 2020: it fell by 10,130 taxi-group rows and 91,979 passenger-car-type-group rows, so a rise or fall in this measure across those years can reflect the denominator change rather than the injury total, and the measure is compared across that break with caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,group,reported_persons_injured,eligible_crash_rows,injured_persons_per_100_crash_rows
2013,Taxi-involved,3511,14943,23.495951
2013,Passenger-car-type-involved,39306,147976,26.562416
2014,Taxi-involved,3256,14927,21.812822
2014,Passenger-car-type-involved,35298,145507,24.258627
2015,Taxi-involved,3081,14837,20.765653
2015,Passenger-car-type-involved,34862,150835,23.112673
2016,Taxi-involved,3734,15266,24.459583
2016,Passenger-car-type-involved,42285,164942,25.636284
2017,Taxi-involved,4412,17005,25.945310
2017,Passenger-car-type-involved,54656,214338,25.499911
2018,Taxi-involved,5201,19204,27.082899
2018,Passenger-car-type-involved,55899,214263,26.088965
2019,Taxi-involved,4676,15879,29.447698
2019,Passenger-car-type-involved,55352,195697,28.284542
2020,Taxi-involved,2673,5749,46.495043
2020,Passenger-car-type-involved,39878,103718,38.448485
2021,Taxi-involved,2706,3947,68.558399
2021,Passenger-car-type-involved,46058,100896,45.648985
2022,Taxi-involved,2574,3802,67.701210
2022,Passenger-car-type-involved,45588,93884,48.557795
2023,Taxi-involved,2653,3643,72.824595
2023,Passenger-car-type-involved,47080,86371,54.509037
2024,Taxi-involved,2726,3761,72.480723
2024,Passenger-car-type-involved,46646,80951,57.622512
2025,Taxi-involved,2584,3692,69.989166
2025,Passenger-car-type-involved,42573,75530,56.365683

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