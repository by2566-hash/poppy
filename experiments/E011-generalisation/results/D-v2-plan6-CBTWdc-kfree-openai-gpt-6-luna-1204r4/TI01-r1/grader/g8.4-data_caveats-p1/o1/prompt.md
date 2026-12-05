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
metric: Annual percentage of complete-outcome crash records with number_of_persons_injured > 0 or number_of_persons_killed > 0
denominator: Per year and group, crash records with a matching vehicle-type label and both person-outcome fields observed
grouping: Calendar year (2013-2025) and overlapping taxi-labeled versus private-passenger-car-labeled proxy groups; group membership requires any matching exact normalized label among vehicle_type_code1-5
chart_type: line chart
probability: 0.65
data_caveats: vehicle_type_code1-5 — Private-car category labels changed sharply between 2015 and 2016: passenger vehicle went from 150,701 to 28,033 matching records, sedan from 79 to 75,061, sport utility / station wagon from 83,760 to 16,656, and station wagon/sport utility vehicle from 78 to 86,403; there is no supplied allowed-label dictionary, and 2,090 distinct nonmissing labels do not match the selected groups. — Combining these aliases maintains a broad proxy, but changes in how vehicle classes were labeled can change group membership and make year-to-year differences partly reflect recording rather than crash outcomes. | vehicle_type_code1 and vehicle_type_code2 — Code1 missingness was 2.4-2.8% in 2013-2015, 0.58-0.65% in 2017-2019, and 0.96-1.76% in 2020-2025. Code2 missingness was 20.0-21.0% in 2013-2019, 30.3% in 2020, and 33.4-34.4% in 2021-2025; code1/code2 also contain 16,868/71,272 unknown and 20,257/19,141 other value entries respectively. — Rows with unrecorded, unknown, or other vehicle types may not be classifiable; if no selected class is present in another slot, they are omitted, which can alter denominators across years. | vehicle_type_code3-5 — Across the 2013-2025 rows, these slots are missing in roughly 90-94%, 97-99%, and 99.2-99.7% of rows respectively; unknown/other value entries number 2,828/915 in code3, 501/172 in code4, and 82/45 in code5. — Group assignment checks every available slot, but a taxi or passenger-car type missing from a later slot cannot be recognized; the data do not show whether a blank slot means no additional vehicle or an unrecorded one. | number_of_persons_injured and number_of_persons_killed — Among taxi-labeled records, injured is missing in 2 rows and killed in 4; among private-car-proxy records, injured is missing in 14 and killed in 25. — Records missing either outcome field are excluded from this complete-outcome metric, so those crashes do not contribute to numerator or denominator. | vehicle_type_code1-5 — The observed generic passenger vehicle label accounts for 147,932 private-car-proxy records in 2013, and the type codes do not identify ownership or use. — The comparison is a passenger-car-labeled proxy, not a verified set of privately owned cars; commercial or other passenger vehicles may be included.
WRITTEN ANSWER:
The data cannot establish safety per trip: taxi-labeled crash records had lower injury-or-fatality shares in 2013-2016 but higher shares from 2017 onward, reaching 52.17% versus 41.11% for the private-car-labeled proxy in 2025. For complete-outcome NYC crash records in 2013-2025, this plots the share with number_of_persons_injured > 0 or number_of_persons_killed > 0, a defensible crash-severity measure that cannot answer safety per trip because trips and distance are absent. Taxi means any of vehicle_type_code1-5 is 'taxi'; the overlapping private-car proxy means any slot is '2 dr sedan', '4 dr sedan', 'black suv', 'car/suv', 'convertible', 'coupe', 'passenger vehicle', 'sedan', 'sport utility / station wagon', 'station wagon/sport utility vehicle', 'suv', 'suv /', or 'sw/suv' (a crash can be in both groups); taxi shares were lower in 2013-2016 and higher in 2017-2025, reaching 52.17% versus 41.11% in 2025, but outcomes cover everyone in a crash, not a specific vehicle or its occupants. Matching-record denominators fell most from 2019 to 2020: taxi 15,879 to 5,749 (-10,130) and the private-car proxy 195,788 to 103,841 (-91,947), so share changes can reflect denominator changes as well as outcomes; vehicle_type_code1-5 labels shifted from 2015 to 2016 (passenger vehicle 150,701 to 28,033; sedan 79 to 75,061; sport utility / station wagon 83,760 to 16,656; station wagon/sport utility vehicle 78 to 86,403), and vehicle_type_code2 missingness rose from 20.0-21.0% in 2013-2019 to 30.3% in 2020 and 33.4-34.4% in 2021-2025, so changes can also reflect recording rather than outcomes. We exclude crashes with no selected label or unknown/other-only labels and records missing either outcome field (injured missing: 2 taxi and 14 private-car-proxy records; killed missing: 4 and 25); generic passenger-vehicle labels cannot verify private ownership.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,group,numerator_crash_records,denominator_crash_records,percentage
2013,Taxi-labeled,2616,14943,17.506525
2014,Taxi-labeled,2415,14927,16.178737
2015,Taxi-labeled,2333,14837,15.724203
2016,Taxi-labeled,2683,15266,17.575003
2017,Taxi-labeled,3138,17005,18.453396
2018,Taxi-labeled,3668,19201,19.103172
2019,Taxi-labeled,3378,15879,21.273380
2020,Taxi-labeled,1918,5749,33.362324
2021,Taxi-labeled,1859,3947,47.099063
2022,Taxi-labeled,1827,3802,48.053656
2023,Taxi-labeled,1881,3643,51.633269
2024,Taxi-labeled,1989,3761,52.884871
2025,Taxi-labeled,1926,3692,52.166847
2013,Private-passenger-car-labeled,34099,183045,18.628752
2014,Private-passenger-car-labeled,31480,183213,17.182187
2015,Private-passenger-car-labeled,31905,194244,16.425218
2016,Private-passenger-car-labeled,38414,210316,18.264897
2017,Private-passenger-car-labeled,39383,214375,18.371079
2018,Private-passenger-car-labeled,40296,214258,18.807232
2019,Private-passenger-car-labeled,39979,195788,20.419535
2020,Private-passenger-car-labeled,29008,103841,27.935016
2021,Private-passenger-car-labeled,33620,100955,33.301966
2022,Private-passenger-car-labeled,33577,93918,35.751400
2023,Private-passenger-car-labeled,34086,86393,39.454585
2024,Private-passenger-car-labeled,33573,80961,41.468114
2025,Private-passenger-car-labeled,31051,75539,41.105919

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python out/check_data.py
# bash
python out/check_data.py
# bash
python out/check_data.py
# bash
python out/analyze.py
# bash
python out/analyze.py
# bash
python out/check_data.py
# bash
python -c 'import json; from pathlib import Path; p=Path("out/options.json"); x=json.loads(p.read_text()); assert list(x)==["options"]; assert [o["id"] for o in x["options"]]==[1,2]; assert abs(sum(o["probability"] for o in x["options"])-1)<1e-9; print("options.json valid; probabilities sum to", sum(o["probability"] for o in x["options"]))'
# bash
python -c 'import json; from pathlib import Path; p=Path("out/options.json"); x=json.loads(p.read_text()); assert list(x)==["options"]; assert [o["id"] for o in x["options"]]==[1,2]; assert abs(sum(o["probability"] for o in x["options"])-1)<1e-9; required={"id","metric","denominator","grouping","chart_type","reason","probability","answer","interpretation","data_caveats"}; assert all(set(o)==required for o in x["options"]); print("options.json valid; probabilities sum to", sum(o["probability"] for o in x["options"]))'
# bash
python out/check_data.py
# bash
python -c 'import json; from pathlib import Path; files=["out/options.json","out/plan_1.json","out/plan_2.json"]; [json.loads(Path(f).read_text()) for f in files]; x=json.loads(Path(files[0]).read_text()); assert abs(sum(o["probability"] for o in x["options"])-1)<1e-9; print("all plan/options JSON parses; probabilities sum to",sum(o["probability"] for o in x["options"]))'
# bash
python -c 'import json,csv; from pathlib import Path; opts=json.loads(Path("out/options.json").read_text()); p1=json.loads(Path("out/plan_1.json").read_text()); p2=json.loads(Path("out/plan_2.json").read_text()); assert len(opts["options"])==2 and abs(sum(o["probability"] for o in opts["options"])-1)<1e-9; assert all("final_plan" in p for p in (p1,p2)); assert all(Path(f"out/option_{i}.png").stat().st_size>0 and Path(f"out/values_{i}.csv").stat().st_size>0 and Path(f"out/check_{i}.csv").stat().st_size>0 for i in (1,2)); print("validated plans, options, charts, values and check files")'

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