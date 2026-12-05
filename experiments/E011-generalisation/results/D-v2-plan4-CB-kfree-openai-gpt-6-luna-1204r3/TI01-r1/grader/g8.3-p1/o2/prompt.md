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
metric: Annual reported persons injured per 100 group-involved crashes, calculated as the sum of nonmissing number_of_persons_injured values divided by group-involved crashes with a nonmissing value, times 100
denominator: Number of group-involved crash rows with a nonmissing number_of_persons_injured value
grouping: Taxi-coded versus passenger-car-coded crash involvement, based on any of vehicle_type_code1..5; taxi-coded means a trimmed code containing TAXI, and passenger-car-coded means a code matching PASSENGER VEHICLE, SEDAN, STATION WAGON, SPORT UTILITY, or SUV; groups may overlap.
chart_type: Annual two-series line chart
probability: 0.45
WRITTEN ANSWER:
In 2025, taxi-coded crashes averaged 70.0 reported injured people per 100 crashes versus 56.4 for passenger-car-coded crashes; this is conditional crash severity, not per-trip risk. This answers how many reported people were injured per 100 crashes involving each code-defined group: in 2025 the values were 70.0 for taxi-coded crashes and 56.4 for passenger-car-coded crashes. The chart covers full calendar years 2013–2025 and counts police-reported NYC crash rows once in each matching group (groups may overlap): taxi-coded means any trimmed vehicle_type_code1..5 contains TAXI, while passenger-car-coded means any such code matches PASSENGER VEHICLE, SEDAN, STATION WAGON, SPORT UTILITY, or SUV; it divides the sum of nonmissing number_of_persons_injured by matching crashes with a nonmissing value, capturing injury burden within reported crashes. It cannot determine safety per trip or identify privately owned cars, because the file has no trip/mileage exposure and the codes neither establish ownership nor assign every injured person to a particular vehicle. The check found 2/136,657 taxi-coded rows and 14/1,934,337 passenger-car-coded rows missing the injury count, excluded from sum and denominator; code5 was missing/unknown/default in 136,028 taxi-coded and 1,924,984 passenger-car-coded rows but was retained when another code identified the group, and denominator counts fell by 10,130 taxi crashes and 91,789 passenger-car crashes from 2019 to 2020, so a rate change across those years can come from the denominator change rather than the injury outcome and the comparison warrants caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,group,crash_rows_with_injury_count,crashes_with_any_person_injured,reported_persons_injured,rows_excluded_missing_injury_count,metric_value,metric
2013,Taxi-coded,14943,2611,3511,0,23.495951281536506,Injured people per 100 crashes
2014,Taxi-coded,14927,2413,3256,0,21.812822402358144,Injured people per 100 crashes
2015,Taxi-coded,14837,2328,3081,0,20.76565343398261,Injured people per 100 crashes
2016,Taxi-coded,15266,2679,3734,0,24.45958338792087,Injured people per 100 crashes
2017,Taxi-coded,17005,3126,4412,1,25.945310202881505,Injured people per 100 crashes
2018,Taxi-coded,19204,3663,5201,1,27.082899395959174,Injured people per 100 crashes
2019,Taxi-coded,15879,3372,4676,0,29.4476982177719,Injured people per 100 crashes
2020,Taxi-coded,5749,1912,2673,0,46.49504261610715,Injured people per 100 crashes
2021,Taxi-coded,3947,1853,2706,0,68.5583987838865,Injured people per 100 crashes
2022,Taxi-coded,3802,1827,2574,0,67.70120988953182,Injured people per 100 crashes
2023,Taxi-coded,3643,1878,2653,0,72.8245951139171,Injured people per 100 crashes
2024,Taxi-coded,3761,1984,2726,0,72.48072321191172,Injured people per 100 crashes
2025,Taxi-coded,3692,1921,2584,0,69.98916576381365,Injured people per 100 crashes
2013,Passenger-car-coded,183044,33960,48201,0,26.33301282751688,Injured people per 100 crashes
2014,Passenger-car-coded,183213,31357,44111,0,24.076348294062104,Injured people per 100 crashes
2015,Passenger-car-coded,194244,31800,44537,0,22.928378740141266,Injured people per 100 crashes
2016,Passenger-car-coded,210027,38237,53638,1,25.538621224890132,Injured people per 100 crashes
2017,Passenger-car-coded,213981,39199,54578,8,25.50600286941364,Injured people per 100 crashes
2018,Passenger-car-coded,213870,40108,55821,4,26.100434843596577,Injured people per 100 crashes
2019,Passenger-car-coded,195439,39794,55296,0,28.293227042708978,Injured people per 100 crashes
2020,Passenger-car-coded,103650,28843,39849,0,38.44573082489146,Injured people per 100 crashes
2021,Passenger-car-coded,100778,33434,46029,1,45.67365893349739,Injured people per 100 crashes
2022,Passenger-car-coded,93790,33410,45552,0,48.56807762021538,Injured people per 100 crashes
2023,Passenger-car-coded,86234,33906,47019,0,54.52489737226616,Injured people per 100 crashes
2024,Passenger-car-coded,80730,33380,46550,0,57.66134027003592,Injured people per 100 crashes
2025,Passenger-car-coded,75323,30857,42473,0,56.38782310847948,Injured people per 100 crashes

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
pwd && ls
# bash
mkdir -p out
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py && python3 -c 'import json,csv; from pathlib import Path; p=Path("out"); options=json.loads((p/"options.json").read_text()); assert len(options["options"])==2; assert abs(sum(o["probability"] for o in options["options"])-1)<0.01; plans=[json.loads((p/f"plan_{i}.json").read_text()) for i in (1,2)]; assert all(x["status"]=="partly" for x in plans); rows={};
for i in (1,2):
 with (p/f"values_{i}.csv").open() as f: rows[i]=list(csv.DictReader(f))
 for g in ("Taxi-coded","Passenger-car-coded"):
  r=next(x for x in rows[i] if x["year"]=="2025" and x["group"]==g); print(i,g,round(float(r["metric_value"]),1),r["crash_rows_with_injury_count"])
print("options JSON valid; probabilities sum to",sum(o["probability"] for o in options["options"]))'
# bash
python3 out/check_data.py
# bash
python3 -c 'import csv,json,re; from pathlib import Path; p=Path("out"); opts=json.loads((p/"options.json").read_text()); print("probabilities",sum(o["probability"] for o in opts["options"]));
for o in opts["options"]: print("option",o["id"],"interpretation sentences",len(re.findall(r"(?<=[.!?])\\s+",o["interpretation"]))+1)
for i in (1,2):
 with (p/f"values_{i}.csv").open() as f: vs=list(csv.DictReader(f))
 for g in ("Taxi-coded","Passenger-car-coded"):
  r=next(x for x in vs if x["year"]=="2025" and x["group"]==g); print(i,g,round(float(r["metric_value"]),1),r["crash_rows_with_injury_count"])
 with (p/f"check_{i}.csv").open() as f: checks={x["fact"]:x["value"] for x in csv.DictReader(f)}
 for g in ("taxi","passenger-car"):
  ys=[int(checks[f"{g} outcome-complete crash rows, {y}"]) for y in range(2013,2026)]; diffs=[(abs(ys[j]-ys[j-1]),j+2013,ys[j]-ys[j-1]) for j in range(1,len(ys))]; print(i,g,"largest adjacent denominator change",max(diffs))'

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