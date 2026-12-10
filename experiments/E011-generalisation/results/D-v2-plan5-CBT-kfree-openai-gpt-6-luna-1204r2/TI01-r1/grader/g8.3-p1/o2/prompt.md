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
metric: annual number of persons injured plus persons killed per 100 eligible crash records
denominator: eligible class crash records with nonmissing number_of_persons_injured and number_of_persons_killed; the same crash row may be in both classes
grouping: calendar year and operational vehicle class (taxi vs. private-car proxy)
chart_type: line chart
probability: 0.45
WRITTEN ANSWER:
In 2025 taxi-listed crash records had 70.2 people injured or killed per 100 records, compared with 56.6 for the private-car proxy, but the data cannot compare per-trip safety. This framing compares, for each calendar year 2013–2025, the sum of number_of_persons_injured and number_of_persons_killed per 100 eligible NYC police-reported crash rows, grouping as Taxi when any of five vehicle type codes contains TAXI and as Private-car proxy when any contains SEDAN, PASSENGER VEHICLE, or SPORT UTILITY VEHICLE; taxi code values themselves are not mapped as cars, but separate code values can place one row in both groups. In 2025 the taxi-listed class has 70.2 injured or killed people per 100 crash records versus 56.6 for the proxy, a defensible measure of recorded casualty burden per crash record, but the people harmed are not attributed to a particular vehicle and this is not safety per trip. The check found 5 taxi-class and 29 proxy-class rows with either summed outcome missing, which are excluded; rows qualify when any of the five type fields matches, while other missing type fields do not disqualify them, and all full calendar years are retained despite vehicle_type_code1 missing/default share changing from 2.660904% in 2015 to 0.583532% in 2017 and its PASSENGER VEHICLE label count falling from 112,947 in 2015 to 0 in 2017 as SEDAN/SPORT UTILITY VEHICLE labels rise from 136 to 190,659. The check also shows the 2019–2020 taxi denominator falls from 15,879 to 5,749 crash rows (10,130 fewer) and the proxy denominator from 195,438 to 103,649 (91,789 fewer), so a change in casualties per 100 records across those years can reflect the changing denominator and not the outcome, and should be read with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,vehicle_class,eligible_crash_records,persons_injured,persons_killed,persons_injured_or_killed,persons_injured_or_killed_per_100_crashes
2013,Taxi,14943,3511,10,3521,23.562872247875262
2014,Taxi,14927,3256,5,3261,21.846318751256113
2015,Taxi,14837,3081,9,3090,20.82631259688616
2016,Taxi,15266,3734,6,3740,24.4988864142539
2017,Taxi,17005,4412,14,4426,26.02763892972655
2018,Taxi,19201,5200,9,5209,27.128795375240873
2019,Taxi,15879,4676,9,4685,29.504376849927578
2020,Taxi,5749,2673,8,2681,46.634197251695944
2021,Taxi,3947,2706,6,2712,68.71041297187737
2022,Taxi,3802,2574,6,2580,67.859021567596
2023,Taxi,3643,2653,5,2658,72.96184463354378
2024,Taxi,3761,2726,8,2734,72.69343259771337
2025,Taxi,3692,2584,9,2593,70.2329360780065
2013,Private-car proxy,147977,39306,142,39448,26.65819688194787
2014,Private-car proxy,145509,35298,114,35412,24.336638970785312
2015,Private-car proxy,150855,34867,118,34985,23.191143813595836
2016,Private-car proxy,201085,51861,169,52030,25.874630131536414
2017,Private-car proxy,213974,54567,176,54743,25.583949451802557
2018,Private-car proxy,213864,55817,184,56001,26.185332734822133
2019,Private-car proxy,195438,55295,169,55464,28.37933257605993
2020,Private-car proxy,103649,39849,203,40052,38.64195505986551
2021,Private-car proxy,100778,46029,211,46240,45.88303002639465
2022,Private-car proxy,93787,45551,206,45757,48.78821158582746
2023,Private-car proxy,86233,47018,181,47199,54.73426646411467
2024,Private-car proxy,80728,46549,173,46722,57.87582994747795
2025,Private-car proxy,75319,42468,163,42631,56.60059214806357

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
pwd && ls
# bash
mkdir out
# bash
python3 out/check_data.py
# bash
python3 -c 'import pandas as pd; d=pd.read_csv("out/check_1.csv"); print(d[d.fact.str.contains("eligible crash rows \(denominator\)")].to_string(index=False)); print("\nOUTCOME MISSING:"); print(d[d.fact.str.contains("population rows missing")].to_string(index=False)); print("\nCOVERAGE:"); print(d[d.fact.str.contains("observed date coverage")].to_string(index=False)); print("\nSELECTED RAW CODE TOTALS BY YEAR (slot occurrences):"); x=d[d.fact.str.contains("value ") & d.fact.str.contains(" rows")].copy(); x["year"]=x.fact.str.extract(r"year (\\d+)").astype(int); x["label"]=x.fact.str.extract(r"value \'(.*?)\' rows")[0]; print(x.groupby(["year","label"]).value.apply(pd.to_numeric).sum().unstack(fill_value=0).to_string())'
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/check_data.py
# bash
python3 out/validate_outputs.py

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