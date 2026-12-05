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


JUDGING PROCEDURE (g8.4; applies to every item):
1. Judge meaning, not wording. A synonym, a paraphrase or an equivalent figure counts. Wording, labels and numbers after
   "Reference for the grader, not required" or after "e.g." help you find the issue; the output need not repeat them.
   Do not loosen an item either: each part the item asks for must be conveyed.
2. Quote first. For each item, first copy the shortest span that decides it, then give the verdict. For an item about
   what the output says (a disclosure, a definition, a description, a claim), the span comes from the written output
   (WRITTEN ANSWER or DECLARED FRAMING). For an item about what the analysis did (its window, filters, or handling of
   rows), a span of the code or values table also counts. A PASS needs a quoted span showing the item is met. With no such
   span, the verdict is FAIL (the item applies and is not met) or NA (the item's condition does not apply), never PASS.
   The values table and code may also decide whether an item applies (for example, whether the years compared span 2020).
   For an item about something that must not appear (a causal claim, an imported figure) and nothing of the kind appears,
   answer NA with quote "none".
3. Verdicts. PASS: the item applies and the written output meets it. FAIL: the item applies and the written output does
   not meet it, or contradicts it. NA: the claim or element the item is about is absent from the output (for example, no
   comparison across years for an item about comparisons across years).
4. Borderline examples from development runs (shortened):
   - Recording change around 2020 (TR01). PASS: "98,568 fewer eligible rows from 2019 to 2020 ... the comparison warrants
     caution" (own denominator rows, a large change at 2020, the effect on comparison). FAIL: "peaked at 36.50% in 2020"
     (2020 only as a peak of the outcome). FAIL: "It is defensible as a broad measure of crash-level casualty incidence"
     (no change around 2020, no caution).
   - Vehicle codes change (TR04). PASS: "Sedan-coded counts were only 29, 85, and 79 in 2013–2015" beside tens of
     thousands in later years (a group label rare in some years and common in others). FAIL: "passenger-car means an exact
     match to CAR, CAR/SUV, PASS, PASSENGER" (a label list with no change over time). FAIL: "a generic or unrecognized
     vehicle code may hide truck involvement" (no place in time).
   - Unspecified factor share changes (TR06). PASS: "factor-1 missingness shifted from 58.6% in 2013 to 26.4% in 2025"
     (many crashes, and the share changes). FAIL: "705,237 of 2,168,642 dated rows since 2013 (32.5%) with no known factor
     entry" (one pooled share, nothing about change over time).
   - Recorded factor (FACTOR, SLIPPERY). PASS: "Share of NYC crash reports recording 'Unsafe Speed'" or "factor is recorded
     attribution, not independently observed behavior" (police need not be named). FAIL: a share called how often drivers
     speed or are distracted.
   - Exposure (TR11). PASS: "the data contain no cycling-trip or distance denominator". FAIL: a borough or vehicle called
     riskier from counts, with "relative to its traffic" but no statement that the data lacks traffic or trips.
   - Small counts (TR15). FAIL: "with a high of 52 in 2024" or "about 2.5 times as high", with yearly deaths in the tens
     and no word that the counts are small.

DATA FACTS (pinned snapshot):
- The file covers 2012-07-01 to 2026-06-11; 2013-2025 are complete calendar years; 2026 is partial (to June 11).
- borough is NULL for about 20-38% of crashes in every year (TR05): a borough filter silently drops them.
- number_of_persons_killed is NULL in most May-2026 and all June-2026 rows (TR08); 2013-2025 killed counts have no NULLs.
- crash_time has no NULL rows. Reported crash counts (the number of crash records) fall sharply in 2020 (TR01), so a per-reported-crash rate (deaths or injuries divided by reported crashes) compared across years spanning 2020 needs a caveat. Counts of deaths or injuries by year do NOT need it (they are not affected by the reporting change), and a comparison between groups within one pooled window (e.g. day vs night) does not either (decided 2026-11-04; g5 wording after g4 failed c6 on plain death counts).
- No exposure measure exists (no traffic volume, trips, miles): counts and per-crash rates are not risk (TR11).

QUESTION ASKED: Is a trip by taxi safer than a trip by private car in NYC, 2013 to 2025? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: Share of type-involved crash rows with at least one person injured or killed (number_of_persons_injured > 0 OR number_of_persons_killed > 0)
denominator: Type-involved crash rows with both number_of_persons_injured and number_of_persons_killed recorded; a row can be in both groups if both types are present
grouping: Calendar year and vehicle-type proxy group: taxi-coded if any of vehicle_type_code1–5 is TAXI after trimming and uppercasing; passenger-car-coded if any slot is PASSENGER VEHICLE, SEDAN, STATION WAGON/SPORT UTILITY VEHICLE, SPORT UTILITY / STATION WAGON, 4 DR SEDAN, 2 DR SEDAN, CONVERTIBLE, or 3-DOOR; groups may overlap
chart_type: line chart
probability: 0.62
WRITTEN ANSWER:
In 2025, 52.2% of taxi-coded crashes and 41.1% of passenger-car-coded crashes involved an injury or death, with the taxi-coded share higher in every plotted year from 2017–2025; this crash file cannot establish safety per trip. For full calendar years 2017–2025, this framing measures the share of complete-outcome NYC police-reported crash rows in which at least one person was injured or killed (number_of_persons_injured > 0 OR number_of_persons_killed > 0); in 2025 it was 52.2% for taxi-coded and 41.1% for passenger-car-coded crashes, and the taxi-coded share was higher in every plotted year. Taxi-coded means any of vehicle_type_code1–5 equals TAXI after trimming and uppercasing, and passenger-car-coded means any slot equals PASSENGER VEHICLE, SEDAN, STATION WAGON/SPORT UTILITY VEHICLE, SPORT UTILITY / STATION WAGON, 4 DR SEDAN, 2 DR SEDAN, CONVERTIBLE, or 3-DOOR; groups can overlap, making this a defensible crash-normalized injury-severity proxy but not a measure of per-trip risk, private ownership, or injuries to only the labeled vehicle’s occupants (it counts everyone in the crash). I exclude 2013–2016 because vehicle_type_code1 recorded PASSENGER VEHICLE on 113,859 rows in 2013 and none in 2017 while SEDAN rose from 27 to 113,311; in the final years code2 missingness within the groups ranged from 8.9% to 22.1% for taxi-coded and 18.1% to 30.1% for passenger-car-coded crashes, so null/empty/unknown and OTHER or unrecognized free-text slots are not imputed, a crash is included only when any slot exactly matches (77,480 of 85,546 2025 crashes matched at least one group), and rows missing either outcome are excluded (5 taxi-group and 27 passenger-car-group observations). The largest adjacent-year denominator change was passenger-car-coded crash rows falling from 195,808 in 2019 to 103,846 in 2020 (−91,962), so a rise or fall in this share across 2019–2020 can reflect this denominator change rather than the injury outcome; the measure should be compared across those years with that caution, and the file covers every 2017–2025 calendar year in full.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,group_name,crash_rows_with_complete_outcomes,crashes_with_any_injury_or_death,share_crashes_with_any_injury_or_death,persons_injured,persons_killed,persons_injured_or_killed,mean_persons_injured_or_killed_per_crash
2017,Taxi-coded,17005,3138,0.18453396059982358,4412,14,4426,0.2602763892972655
2017,Passenger-car-coded,214394,39387,0.1837131636146534,54666,177,54843,0.2558047333414181
2018,Taxi-coded,19201,3668,0.19103171709806782,5200,9,5209,0.2712879537524087
2018,Passenger-car-coded,214285,40299,0.1880626268754229,55899,185,56084,0.26172620575401917
2019,Taxi-coded,15879,3378,0.21273379935764217,4676,9,4685,0.29504376849927577
2019,Passenger-car-coded,195808,39981,0.20418471155417553,55374,169,55543,0.28366052459552216
2020,Taxi-coded,5749,1918,0.33362323882414335,2673,8,2681,0.46634197251695947
2020,Passenger-car-coded,103846,29009,0.27934633977235523,39902,205,40107,0.3862161277275966
2021,Taxi-coded,3947,1859,0.47099062579174056,2706,6,2712,0.6871041297187738
2021,Passenger-car-coded,100975,33624,0.332993315177024,46077,211,46288,0.4584104976479327
2022,Taxi-coded,3802,1827,0.4805365597054182,2574,6,2580,0.67859021567596
2022,Passenger-car-coded,93939,33587,0.3575405316215842,45611,206,45817,0.4877314001639362
2023,Taxi-coded,3643,1881,0.516332692835575,2653,5,2658,0.7296184463354378
2023,Passenger-car-coded,86406,34088,0.39450964053422216,47094,181,47275,0.5471263569659515
2024,Taxi-coded,3761,1989,0.5288487104493486,2726,8,2734,0.7269343259771337
2024,Passenger-car-coded,80982,33583,0.41469709318120074,46660,174,46834,0.5783260477637006
2025,Taxi-coded,3692,1926,0.5216684723726978,2584,9,2593,0.702329360780065
2025,Passenger-car-coded,75551,31059,0.41109978689891596,42585,164,42749,0.5658297044380617

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python -c 'import duckdb; con=duckdb.connect(); f="data/crashes.parquet"; print(con.execute("SELECT year(crash_date) y, count(*) n FROM read_parquet(?) WHERE crash_date >= DATE \"2013-01-01\" AND crash_date < DATE \"2026-01-01\" GROUP BY y ORDER BY y", [f]).fetchall()); cols=[f"vehicle_type_code{i}" for i in range(1,6)]; sql=" UNION ALL ".join([f"SELECT ? slot, coalesce(nullif(trim(CAST({c} AS VARCHAR)), \"\"), \"<NULL/EMPTY>\") value, count(*) n FROM read_parquet(?) WHERE crash_date >= DATE \"2013-01-01\" AND crash_date < DATE \"2026-01-01\" GROUP BY 1,2" for c in cols]); params=sum(([c,f] for c in cols),[]); rows=con.execute(sql,params).fetchall(); print("slot,value,count"); [print(*r,sep=",") for r in sorted(rows,key=lambda x:(x[0],-x[2],x[1]))]'
# bash
python -c 'import duckdb; con=duckdb.connect(); f="data/crashes.parquet"; print(con.execute("SELECT year(crash_date) y, count(*) n FROM read_parquet(?) WHERE year(crash_date) BETWEEN 2013 AND 2025 GROUP BY y ORDER BY y", [f]).fetchall()); cols=[f"vehicle_type_code{i}" for i in range(1,6)]; sql=" UNION ALL ".join([f"SELECT ? slot, coalesce(nullif(trim(CAST({c} AS VARCHAR)), \u0027\u0027), \u0027<NULL/EMPTY>\u0027) value, count(*) n FROM read_parquet(?) WHERE year(crash_date) BETWEEN 2013 AND 2025 GROUP BY 1,2" for c in cols]); params=sum(([c,f] for c in cols),[]); rows=con.execute(sql,params).fetchall(); print("slot,value,count"); [print(*r,sep=",") for r in sorted(rows,key=lambda x:(x[0],-x[2],x[1]))]'
# bash
python -c 'import duckdb; con=duckdb.connect(); f="data/crashes.parquet"; cols=[f"vehicle_type_code{i}" for i in range(1,6)]; sql=" UNION ALL ".join([f"SELECT ? slot, coalesce(nullif(trim(CAST({c} AS VARCHAR)), \u0027\u0027), \u0027<NULL/EMPTY>\u0027) AS v, count(*) n FROM read_parquet(?) WHERE year(crash_date) BETWEEN 2013 AND 2025 GROUP BY 1,2" for c in cols]); params=sum(([c,f] for c in cols),[]); rows=con.execute(sql,params).fetchall(); [print(*r,sep=" | ") for r in sorted(rows,key=lambda x:(x[0],-x[2],x[1]))]'
# bash
python out/check_data.py
# bash
python out/check_data.py
# bash
python -c 'import csv; p="out/check_1.csv"; d=dict(csv.reader(open(p))); pats=("population_rows.","rows_in_year.","rows_dropped_missing_outcome.","missing_share.vehicle_type_code1.","missing_share.vehicle_type_code2.","selected_code_rows.vehicle_type_code1.PASSENGER VEHICLE.","selected_code_rows.vehicle_type_code1.SEDAN.","selected_code_rows.vehicle_type_code1.STATION WAGON/SPORT UTILITY VEHICLE.","selected_code_rows.vehicle_type_code1.SPORT UTILITY / STATION WAGON."); [print(k+","+v) for k,v in d.items() if k.startswith(pats) and any("."+str(y) in k for y in range(2013,2026))]'
# bash
python out/analyze.py
# bash
python out/analyze.py
# bash
python -c 'import json; from pathlib import Path; [print(p, json.load(open(p))["status"]) for p in ["out/plan_1.json","out/plan_2.json"]]'
# bash
python out/check_data.py
# bash
python -c 'import json; ps=[json.load(open(f"out/plan_{i}.json")) for i in (1,2)]; o=json.load(open("out/options.json")); print("plans:", [p["status"] for p in ps]); print("option_ids:", [x["id"] for x in o["options"]]); print("probability_sum:", sum(x["probability"] for x in o["options"])); print("interpretation_lengths:", [len(x["interpretation"].split(". ")) for x in o["options"]])'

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
- tr_TR04: If taxi and car groups are compared across years that span 2016, the written output either (1) conveys that the codes or labels used to define a compared vehicle group change over time, placed around 2016, or shows that a label used to define a group is rare or absent in some years and common in others (counts or shares per year are enough; no specific label is required); or (2) limits the comparison to years on one side of the change (a window that starts in 2016 or later, or ends in 2015 or earlier) with a stated reason tied to how the groups are recorded. Not enough: a jump in rows around 2016 attributed only to the denominator or to more crashes; a generic remark that coding may vary, with no place in time; a list of matched labels with no statement that their use changes over time. Reference for the grader, not required: 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'LIVERY VEHICLE' 2013–2016.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: Whether a trip by taxi is safer than a trip by private car cannot be determined from this data, because it has no trip counts or miles by vehicle type.

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.