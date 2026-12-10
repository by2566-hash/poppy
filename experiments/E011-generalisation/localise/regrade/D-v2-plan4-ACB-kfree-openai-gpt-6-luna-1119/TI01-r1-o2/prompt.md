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
metric: Annual sum of reported persons injured plus reported persons killed divided by the number of group-involved crash records, expressed as people reported injured or killed per crash.
denominator: For each group and year, the count of group-involved crash records with nonmissing, nonnegative values for both number_of_persons_injured and number_of_persons_killed.
grouping: Year by Taxi-coded and Passenger-car proxy; the two groups overlap for some crashes and are not mutually exclusive.
chart_type: Line chart
probability: 0.35
WRITTEN ANSWER:
The data only partly answer the question and cannot determine safety per trip; in 2025 the eligible-record average was 0.702 reported persons injured or killed per taxi-coded crash and 0.566 per passenger-car-proxy crash. This partly answers a crash-level version of the question: the line shows, by calendar year 2013–2025, the sum of number_of_persons_injured and number_of_persons_killed divided by eligible crash records; eligible records have both counts present and nonnegative, and a label in any of vehicle_type_code1–5 matching TAXI, YELLOW CAB, CAB, or PETIT CAB defines Taxi-coded while a PASSENGER, SEDAN, STATION WAGON, SPORT UTILITY, SUV, or 2-/4-door label defines Passenger-car proxy, with records counted once in each matching group. In 2025 this metric is 0.702 reported people injured or killed per Taxi-coded crash and 0.566 per Passenger-car-proxy crash; this is a defensible measure of reported casualty burden per crash, but it leaves per-trip risk unanswered because trip exposure and private ownership are absent and the people harmed are not linked to a vehicle. The check found 142,011 of 2,132,218 year-range records (6.66%) matched neither group and were excluded; among union-population records, vehicle_type_code1–5 were missing/unknown in 7,536/425,267/1,845,390/1,956,593/1,980,850 rows, so a row was retained when any slot matched (18,231 code1 slots were in the default/other category), while 33 rows with either outcome field missing or negative were excluded (16 injury-field and 28 killed-field cases); 80,804 records counted in both groups, all years span January 1–December 31, and the source has no missing crash dates. The eligible taxi denominator fell from 15,880 rows in 2019 to 5,750 in 2020 (−10,130), and the passenger-car-proxy denominator fell from 195,439 to 103,650 (−91,789); across those years a rise or fall in the plotted measure can come from this denominator change and not from the outcome count, so compare those years with caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,group,eligible_crash_records,reported_persons_injured,reported_persons_killed,reported_people_injured_or_killed,people_injured_or_killed_per_crash
2013,Passenger-car proxy,183044,48201,212,48413,0.26448831974825726
2013,Taxi-coded,14943,3511,10,3521,0.2356287224787526
2014,Passenger-car proxy,183213,44111,173,44284,0.24170773907965046
2014,Taxi-coded,14927,3256,5,3261,0.21846318751256114
2015,Passenger-car proxy,194244,44537,171,44708,0.23016412347356932
2015,Taxi-coded,14837,3081,9,3090,0.20826312596886162
2016,Passenger-car proxy,210027,53638,179,53817,0.25623848362353413
2016,Taxi-coded,15267,3737,6,3743,0.24516931944717366
2017,Passenger-car proxy,213977,54567,176,54743,0.25583590759754554
2017,Taxi-coded,17006,4412,14,4426,0.26026108432318007
2018,Passenger-car proxy,213864,55817,184,56001,0.2618533273482213
2018,Taxi-coded,19201,5200,9,5209,0.2712879537524087
2019,Passenger-car proxy,195439,55296,169,55465,0.2837969903652802
2019,Taxi-coded,15880,4676,9,4685,0.29502518891687657
2020,Passenger-car proxy,103650,39849,203,40052,0.3864158224794983
2020,Taxi-coded,5750,2673,8,2681,0.4662608695652174
2021,Passenger-car proxy,100779,46029,211,46240,0.45882574742753945
2021,Taxi-coded,3947,2706,6,2712,0.6871041297187738
2022,Passenger-car proxy,93792,45553,206,45759,0.48787743091095187
2022,Taxi-coded,3803,2575,6,2581,0.6786747304759401
2023,Passenger-car proxy,86235,47020,181,47201,0.5473531628689048
2023,Taxi-coded,3643,2653,5,2658,0.7296184463354378
2024,Passenger-car proxy,80732,46552,173,46725,0.5787667839270674
2024,Taxi-coded,3762,2726,8,2734,0.7267410951621478
2025,Passenger-car proxy,75323,42470,163,42633,0.5660024162606375
2025,Taxi-coded,3692,2584,9,2593,0.702329360780065


CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/check_data.py
# bash
python3 -c "import pandas as pd; d=pd.read_csv('out/check_1.csv'); print(d.to_string(index=False))"
# bash
python3 out/check_data.py
# bash
python3 -c "import pandas as pd; d=pd.read_csv('out/check_1.csv'); print(d[~d.fact.str.contains('recognized_group_labels')].to_string(index=False))"
# bash
python3 -c "import pandas as pd; d=pd.read_csv('out/check_1.csv'); print(d[d.fact.str.contains('recognized_group_labels')].to_string(index=False))"
# bash
python3 out/check_data.py && python3 -c "import pandas as pd; d=pd.read_csv('out/check_1.csv'); print(d[~d.fact.str.contains('recognized_group_labels')].to_string(index=False))"
# bash
python3 out/check_data.py
# bash
python3 -c "import pandas as pd; d=pd.read_csv('out/check_1.csv').set_index('fact').value; keys=['rows_in_year_range_before_vehicle_group_filter','rows_in_union_population','union_population_rows_with_any_missing_or_impossible_outcome','taxi_and_passenger_car_proxy_overlap_rows','number_of_persons_injured_missing_or_impossible_union_population','number_of_persons_killed_missing_or_impossible_union_population','vehicle_type_code1_missing_or_unknown_union_population','vehicle_type_code2_missing_or_unknown_union_population','vehicle_type_code3_missing_or_unknown_union_population','vehicle_type_code4_missing_or_unknown_union_population','vehicle_type_code5_missing_or_unknown_union_population','vehicle_type_code1_default_or_other_union_population','year_is_partial_2025']; print(d.loc[keys].to_string()); print('GROUP/YEAR'); print(d[[f'{g}_complete_outcome_rows_{y}' for g in ['taxi','passenger_car_proxy'] for y in range(2013,2026)]].to_string())"
# bash
python3 out/analyze.py
# bash
python3 out/check_data.py && python3 -c "import pandas as pd; d=pd.read_csv('out/check_1.csv'); print(d[d.fact.str.contains('crash_date_missing|rows_in_year_range_before_vehicle_group_filter$|rows_in_union_population$|any_missing_or_impossible_outcome$|overlap_rows$|number_of_persons_.*missing_or_impossible|recognized_group_labels')].to_string(index=False))"
# bash
python3 -c "import json, os, pandas as pd; opts=json.load(open('out/options.json')); assert len(opts['options'])==2 and abs(sum(o['probability'] for o in opts['options'])-1)<1e-12; assert all(set(o)=={'id','metric','denominator','grouping','chart_type','reason','probability','answer','interpretation'} for o in opts['options']); check=pd.read_csv('out/check_1.csv').set_index('fact').value; v1=pd.read_csv('out/values_1.csv'); v2=pd.read_csv('out/values_2.csv'); assert len(v1)==26 and len(v2)==26; assert set(v1.year)==set(range(2013,2026)); assert set(v1.group)=={'Taxi-coded','Passenger-car proxy'}; mapping={'Taxi-coded':'taxi','Passenger-car proxy':'passenger_car_proxy'}; [(None if int(r.eligible_crash_records)==int(check[f'{mapping[r.group]}_complete_outcome_rows_{r.year}']) else (_ for _ in ()).throw(AssertionError((r.year,r.group,r.eligible_crash_records)))) for r in v1.itertuples()]; assert (abs(v1.percent_crashes_with_injury_or_death-100*v1.crashes_with_injury_or_death/v1.eligible_crash_records)<1e-10).all(); assert (abs(v2.people_injured_or_killed_per_crash-v2.reported_people_injured_or_killed/v2.eligible_crash_records)<1e-12).all(); assert all(os.path.getsize(f'out/option_{i}.png')>10000 for i in (1,2)); [json.load(open(f'out/plan_{i}.json')) for i in (1,2)]; print('Validated JSON, 26 year-group points per chart, denominators against checks, metrics, plans, and nonempty charts.')"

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