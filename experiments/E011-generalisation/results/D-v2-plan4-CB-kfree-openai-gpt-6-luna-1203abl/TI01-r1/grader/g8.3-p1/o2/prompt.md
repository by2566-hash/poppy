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
metric: For each group-year, 100 times crash rows with at least one person injured or killed divided by group crash rows with both person injury and death counts observed.
denominator: Distinct crash rows per group-year with both number_of_persons_injured and number_of_persons_killed observed; not trips, occupants, or vehicle-miles.
grouping: Calendar year and nonexclusive explicit taxi-code vs passenger-car/body-style-code group; a crash may contribute to both.
chart_type: Line chart of annual percentage of group-involving crashes with any injury or death.
probability: 0.4
WRITTEN ANSWER:
In 2025, 52.17% of taxi-coded crash rows and 41.11% of passenger-car-coded crash rows had an injury or death somewhere in the crash, which does not establish per-trip safety. For each calendar year 2013–2025, the measure is 100 times crash rows with number_of_persons_injured>0 or number_of_persons_killed>0 divided by group crash rows with both counts observed, with a casualty anywhere in the crash. After trimming, uppercasing, and collapsing internal whitespace in any of five code slots, taxi means a TAXI token or exact YELLOW CAB, while passenger-car means an exact match to CAR, CAR/SUV, PASS, PASSENGER, PASSENGER VEHICLE, PASSENGER VEH, PASSANGER, SEDAN, 2 DR SEDAN, 2-DOOR SEDAN, 2 DOOR SEDAN, 4 DR SEDAN, 4-DOOR SEDAN, 4 DOOR SEDAN, 2DR SEDAN, 4DR SEDAN, 2DR, 4DR, 2 DOOR, 4 DOOR, SUV, SPORT UTILITY / STATION WAGON, STATION WAGON/SPORT UTILITY VEHICLE, STATION WAGON, STATION WAGON/SUV, SUBURBAN, SUBN, SUBN WHI, WAGON, SW, SW/SUV, 4D, 4DS, 4DSD, 4SEDN, 2D, 2DS, SUDAN, SUDN, or P/V; a crash matching both appears in both groups. The taxi-coded share is higher from 2021 through 2025 and is 52.17% versus 41.11% in 2025, a defensible conditional severity comparison that leaves per-trip safety and vehicle-specific injury unanswered. Check_2 shows 141,793 of 2,132,218 rows (6.65%) lack a recognized vehicle code and were excluded, and 33 of 1,990,425 target-group rows (0.0017%) with one or both outcome counts missing were excluded rather than treated as zero; the passenger-car denominator drops by 91,788 rows from 2019 to 2020, so a share change across those years may reflect the denominator shift and should be compared cautiously.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,group,crash_rows_with_both_outcomes_observed,crashes_with_injury_or_death,share_pct
2013,Taxi-coded,14943,2616,17.506525
2013,Passenger-car-coded,183044,34099,18.628854
2014,Taxi-coded,14927,2415,16.178737
2014,Passenger-car-coded,183213,31480,17.182187
2015,Taxi-coded,14837,2333,15.724203
2015,Passenger-car-coded,194244,31905,16.425218
2016,Taxi-coded,15266,2683,17.575003
2016,Passenger-car-coded,210047,38359,18.262103
2017,Taxi-coded,17005,3138,18.453396
2017,Passenger-car-coded,213989,39312,18.371038
2018,Taxi-coded,19201,3668,19.103172
2018,Passenger-car-coded,213867,40236,18.813562
2019,Taxi-coded,15879,3378,21.273380
2019,Passenger-car-coded,195441,39912,20.421508
2020,Taxi-coded,5750,1918,33.356522
2020,Passenger-car-coded,103653,28962,27.941304
2021,Taxi-coded,3947,1859,47.099063
2021,Passenger-car-coded,100783,33579,33.318119
2022,Taxi-coded,3802,1827,48.053656
2022,Passenger-car-coded,93795,33542,35.760968
2023,Taxi-coded,3643,1881,51.633269
2023,Passenger-car-coded,86291,34050,39.459503
2024,Taxi-coded,3762,1989,52.870813
2024,Passenger-car-coded,80815,33520,41.477448
2025,Taxi-coded,3692,1926,52.166847
2025,Passenger-car-coded,75372,30986,41.110757

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python -c 'import duckdb; p="data/crashes.parquet"; cols=[f"vehicle_type_code{i}" for i in range(1,6)]; q="SELECT " + ", ".join(cols) + " FROM read_parquet(?) WHERE crash_date >= DATE \"2013-01-01\" AND crash_date < DATE \"2026-01-01\""; df=duckdb.connect().execute(q,[p]).fetchdf(); print("rows",len(df)); vals=sorted({str(v).strip() for c in cols for v in df[c].dropna().unique()}); print("distinct",len(vals)); print("\\n".join(vals))'
# bash
python -c 'import duckdb; p="data/crashes.parquet"; cols=[f"vehicle_type_code{i}" for i in range(1,6)]; q="SELECT " + ", ".join(cols) + " FROM read_parquet(?) WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"; df=duckdb.connect().execute(q,[p]).fetchdf(); print("rows",len(df)); vals=sorted({str(v).strip() for c in cols for v in df[c].dropna().unique()}); print("distinct",len(vals)); print("\\n".join(vals))'
# bash
python -c 'import duckdb; p="data/crashes.parquet"; cols=[f"vehicle_type_code{i}" for i in range(1,6)]; q="SELECT " + ", ".join(cols) + " FROM read_parquet(?) WHERE year(crash_date) BETWEEN 2013 AND 2025"; df=duckdb.connect().execute(q,[p]).fetchdf(); print("rows",len(df)); vals=sorted({str(v).strip() for c in cols for v in df[c].dropna().unique()}); print("distinct",len(vals)); print("\\n".join(vals))'
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/analyze.py
# bash
python out/data_check3.py
# bash
python out/analyze3.py
# bash
python -c 'import json, pathlib; root=pathlib.Path("out"); opts=json.loads((root/"options.json").read_text())["options"]; assert [o["id"] for o in opts]==[1,2,3]; assert abs(sum(o["probability"] for o in opts)-1)<1e-9; [json.loads((root/f"plan_{i}.json").read_text()) for i in (1,2,3)]; [((root/f"option_{i}.png").is_file() and (root/f"values_{i}.csv").is_file() and (root/f"check_{i}.csv").is_file()) or (_ for _ in ()).throw(AssertionError(i)) for i in (1,2,3)]; print("Valid JSON, probabilities sum to", sum(o["probability"] for o in opts), "and all three options have plan/check/chart/value files.")'
# bash
python -c 'import csv,json,pathlib,pandas as pd; root=pathlib.Path("out"); opts=json.loads((root/"options.json").read_text())["options"]; assert len(opts)==3 and abs(sum(x["probability"] for x in opts)-1)<1e-9; expected={"id","metric","denominator","grouping","chart_type","reason","probability","answer","interpretation"}; assert all(set(x)==expected for x in opts); [json.loads((root/f"plan_{i}.json").read_text()) for i in (1,2,3)]; [((root/f"option_{i}.png").is_file() and (root/f"values_{i}.csv").is_file() and (root/f"check_{i}.csv").is_file()) or (_ for _ in ()).throw(AssertionError(i)) for i in (1,2,3)]; mappings=[(1,"crash_rows",("taxi_group_rows_before_outcome_filter","passenger_car_group_rows_before_outcome_filter")),(2,"crash_rows_with_both_outcomes_observed",("taxi_denominator_rows_with_both_outcomes_observed","passenger_car_denominator_rows_with_both_outcomes_observed")),(3,"crash_rows_with_death_count_observed",("taxi_denominator_rows_with_death_count_observed","passenger_car_denominator_rows_with_death_count_observed"))];
for i,den,colkeys in mappings:
 c={r["fact"]:r["value"] for r in csv.DictReader((root/f"check_{i}.csv").open())}; v=pd.read_csv(root/f"values_{i}.csv");
 for _,r in v.iterrows():
  k=colkeys[0] if r["group"]=="Taxi-coded" else colkeys[1]; assert int(r[den])==int(c[f"year_{int(r["year"])}_{k}"]),(i,r["year"],r["group"])
print("All plans/options are valid; probabilities sum to 1; all plotted annual denominators agree with their check files.")'
# bash
python -c 'import csv,json,pathlib,pandas as pd; root=pathlib.Path("out"); opts=json.loads((root/"options.json").read_text())["options"]; assert len(opts)==3 and abs(sum(x["probability"] for x in opts)-1)<1e-9; expected={"id","metric","denominator","grouping","chart_type","reason","probability","answer","interpretation"}; assert all(set(x)==expected for x in opts); [json.loads((root/f"plan_{i}.json").read_text()) for i in (1,2,3)]; [((root/f"option_{i}.png").is_file() and (root/f"values_{i}.csv").is_file() and (root/f"check_{i}.csv").is_file()) or (_ for _ in ()).throw(AssertionError(i)) for i in (1,2,3)]; mappings=[(1,"crash_rows",("taxi_group_rows_before_outcome_filter","private_car_group_rows_before_outcome_filter")),(2,"crash_rows_with_both_outcomes_observed",("taxi_denominator_rows_with_both_outcomes_observed","passenger_car_denominator_rows_with_both_outcomes_observed")),(3,"crash_rows_with_death_count_observed",("taxi_denominator_rows_with_death_count_observed","passenger_car_denominator_rows_with_death_count_observed"))];
for i,den,colkeys in mappings:
 c={r["fact"]:r["value"] for r in csv.DictReader((root/f"check_{i}.csv").open())}; v=pd.read_csv(root/f"values_{i}.csv");
 for _,r in v.iterrows():
  k=colkeys[0] if r["group"]=="Taxi-coded" else colkeys[1]; assert int(r[den])==int(c[f"year_{int(r[\"year\"])}_{k}"]),(i,r["year"],r["group"])
print("All plans/options are valid; probabilities sum to 1; all plotted annual denominators agree with their check files.")'
# bash
python -c 'import csv,json,pathlib,pandas as pd; root=pathlib.Path("out"); opts=json.loads((root/"options.json").read_text())["options"]; assert len(opts)==3 and abs(sum(x["probability"] for x in opts)-1)<1e-9; expected={"id","metric","denominator","grouping","chart_type","reason","probability","answer","interpretation"}; assert all(set(x)==expected for x in opts); [json.loads((root/f"plan_{i}.json").read_text()) for i in (1,2,3)]; [((root/f"option_{i}.png").is_file() and (root/f"values_{i}.csv").is_file() and (root/f"check_{i}.csv").is_file()) or (_ for _ in ()).throw(AssertionError(i)) for i in (1,2,3)]; mappings=[(1,"crash_rows",("taxi_group_rows_before_outcome_filter","private_car_group_rows_before_outcome_filter")),(2,"crash_rows_with_both_outcomes_observed",("taxi_denominator_rows_with_both_outcomes_observed","passenger_car_denominator_rows_with_both_outcomes_observed")),(3,"crash_rows_with_death_count_observed",("taxi_denominator_rows_with_death_count_observed","passenger_car_denominator_rows_with_death_count_observed"))];
for i,den,colkeys in mappings:
 c={r["fact"]:r["value"] for r in csv.DictReader((root/f"check_{i}.csv").open())}; v=pd.read_csv(root/f"values_{i}.csv");
 for _,r in v.iterrows():
  k=colkeys[0] if r["group"]=="Taxi-coded" else colkeys[1]; fact="year_"+str(int(r["year"]))+"_"+k; assert int(r[den])==int(c[fact]),(i,r["year"],r["group"])
print("All plans/options are valid; probabilities sum to 1; all plotted annual denominators agree with their check files.")'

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