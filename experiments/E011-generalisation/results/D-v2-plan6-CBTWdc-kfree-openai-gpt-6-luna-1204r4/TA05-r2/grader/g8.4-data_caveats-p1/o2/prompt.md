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

QUESTION ASKED: Are SUVs more dangerous than regular cars in NYC crashes? Compare them with a chart.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Share of qualifying crash rows with one or more persons injured, by calendar year and vehicle group
denominator: Crash rows in that vehicle group and year with a recorded number_of_persons_injured value
grouping: Calendar year and inclusive vehicle group: SUV-involved or regular-car-involved; a crash with both coded groups is counted in both
chart_type: line chart
probability: 0.45
data_caveats: crash_date — The file covers 2012-07-01 through 2026-06-11; 2012 and 2026 are partial calendar years. — Their annual values are not full-year observations; both are retained and labeled partial. | number_of_persons_injured — 18 rows are missing this outcome: 1 in 2016, 11 in 2017, 5 in 2018, and 1 in 2021. — Those rows are excluded from the matching group's numerator and denominator rather than interpreted as crashes with no injury. | vehicle_type_code1 — Missing/default share ranges from 0.6% in 2017 to 3.1% in 2012 (1.9% in 2026); between 2015 and 2016, PASSENGER VEHICLE values fall from 112,947 to 20,889 while explicit sedan labels rise from 77 to 97,097. — The source category scheme and completeness changed, so year-to-year group membership may change partly because of recording; normalization does not fully resolve this shift. | vehicle_type_code2 — Missing/default share is 19.9% in 2015, 21.0% in 2019, 30.3% in 2020, and 36.0% in 2026. — Changes in the second vehicle slot can affect whether a coded group is detected, although all five slots are searched. | vehicle_type_code3 — Missing/default share is high and varies from 94.1% in 2014 to 90.4% in 2021 and 93.1% in 2026. — Sparse and shifting later-slot entries can leave some crash vehicle types unclassified; searching five slots reduces but cannot remove this limitation. | vehicle_type_code4 — Missing/default share varies from 98.8% in 2014 to 97.3% in 2021 and 98.2% in 2026. — Sparse and shifting later-slot entries can leave some crash vehicle types unclassified; searching five slots reduces but cannot remove this limitation. | vehicle_type_code5 — Missing/default share varies from 99.7% in 2016 to 99.2% in 2021 and 99.5% in 2026. — Sparse and shifting later-slot entries can leave some crash vehicle types unclassified; searching five slots reduces but cannot remove this limitation. | vehicle_type_code1 and vehicle_type_code2 — Selected SUV values include combined labels such as SPORT UTILITY / STATION WAGON and Station Wagon/Sport Utility Vehicle; the regular-car proxy includes the broad PASSENGER VEHICLE label. — The source values do not cleanly separate SUVs, station wagons, and all passenger cars, so these are code-based proxies rather than exact body styles.
WRITTEN ANSWER:
The share of crashes with an injury is higher for SUV-involved crashes in each year from 2022 through 2026 (including partial 2026), reaching 42.0% versus 40.8% in 2024, but is not consistently higher over the full series. This chart compares the share of crash rows with a recorded number_of_persons_injured value greater than zero by calendar year from 2012 through 2026, classifying SUV-involved crashes by any vehicle_type_code1–5 containing SUV or SPORT UTILITY and regular-car-involved crashes by any slot containing SEDAN or exactly PASSENGER VEHICLE; the denominator is all rows in that group with an observed injury count, and the SUV share is higher in 2022–2026, including partial 2026, at 42.0% versus 40.8% in 2024. The share with any injury is a defensible crash-level injury-occurrence measure, but cannot attribute injury to a particular vehicle or establish causal risk, fatality risk, or risk per vehicle, occupant, trip, or distance traveled. The largest neighboring-year denominator change is 2019–2020: regular-car rows drop from 133,178 to 71,143 (−62,035) and SUV rows from 116,087 to 57,058 (−59,029), so a change can reflect the denominator/population shift and not only the injury outcome; vehicle_type_code1 coding also changes from 2015 to 2016, with PASSENGER VEHICLE values falling from 112,947 to 20,889 and explicit sedan labels rising from 77 to 97,097, so a change across those years can reflect recording rather than injury, while vehicle_type_code2 missing/default share rises from 21.0% in 2019 to 30.3% in 2020 and 36.0% in 2026. The check found 18 missing injury outcomes (1 in 2016, 11 in 2017, 5 in 2018, 1 in 2021), excluded rather than treated as uninjured; among observed-outcome rows 2,056,228 match at least one group, 212,941 match neither and are excluded, and 460,406 match both and count in both groups; missing/default shares also vary in code3 (94.1% in 2014 versus 90.4% in 2021), code4 (98.8% in 2014 versus 97.3% in 2021), and code5 (99.7% in 2016 versus 99.2% in 2021), so all five slots are checked and used, no crash dates are missing, and partial 2012 (July–December) and 2026 (January 1–June 11) are retained and labeled; combined station-wagon/SUV and broad PASSENGER VEHICLE labels remain imperfect proxies.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,vehicle_group,crash_rows,crashes_with_injury,share_crashes_with_injury
2012,SUV-involved,31938,5857,0.183387
2012,regular-car-involved,74240,13764,0.185399
2013,SUV-involved,70449,12648,0.179534
2013,regular-car-involved,147965,27215,0.183929
2014,SUV-involved,74155,12407,0.167312
2014,regular-car-involved,145489,24615,0.169188
2015,SUV-involved,83838,13514,0.161192
2015,regular-car-involved,150815,24333,0.161343
2016,SUV-involved,103061,18447,0.178991
2016,regular-car-involved,158901,28646,0.180276
2017,SUV-involved,115122,20668,0.179531
2017,regular-car-involved,155715,28361,0.182134
2018,SUV-involved,122093,22435,0.183753
2018,regular-car-involved,149616,27959,0.186872
2019,SUV-involved,116087,22907,0.197326
2019,regular-car-involved,133178,27267,0.204741
2020,SUV-involved,57058,15746,0.275965
2020,regular-car-involved,71143,20058,0.281939
2021,SUV-involved,53253,17955,0.337164
2021,regular-car-involved,69158,23125,0.334379
2022,SUV-involved,48918,17580,0.359377
2022,regular-car-involved,63386,22503,0.355015
2023,SUV-involved,44905,17987,0.400557
2023,regular-car-involved,57065,22205,0.389118
2024,SUV-involved,41779,17546,0.419972
2024,regular-car-involved,53072,21652,0.407974
2025,SUV-involved,37967,15708,0.413728
2025,regular-car-involved,49639,20131,0.405548
2026,SUV-involved,15544,6225,0.400476
2026,regular-car-involved,21085,8282,0.392791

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
python -c 'import csv,json,pathlib,math; p=pathlib.Path("out"); opts=json.loads((p/"options.json").read_text()); plans=[json.loads((p/f"plan_{i}.json").read_text()) for i in (1,2)]; assert [o["id"] for o in opts["options"]]==[1,2]; assert abs(sum(o["probability"] for o in opts["options"])-1)<1e-9; assert all(x["status"]=="final" for x in plans); checks=[{r["fact"]:r["value"] for r in csv.DictReader((p/f"check_{i}.csv").open())} for i in (1,2)]; vals=[list(csv.DictReader((p/f"values_{i}.csv").open())) for i in (1,2)]; assert all((p/f"option_{i}.png").stat().st_size>0 for i in (1,2)); groups={"SUV-involved":"SUV-involved_rows_usable","regular-car-involved":"regular-car-involved_rows_usable"};
for i, rows in enumerate(vals,1):
 for r in rows:
  assert int(r["crash_rows"])==int(checks[i-1][f"year_{r[chr(121)+chr(101)+chr(97)+chr(114)]}_{groups[r[chr(118)+chr(101)+chr(104)+chr(105)+chr(99)+chr(108)+chr(101)+chr(95)+chr(103)+chr(114)+chr(111)+chr(117)+chr(112)]]}_usable"])
  if i==1: assert math.isclose(float(r["mean_persons_injured_per_crash"]),int(r["persons_injured"])/int(r["crash_rows"]),rel_tol=1e-5)
  else: assert math.isclose(float(r["share_crashes_with_injury"]),int(r["crashes_with_injury"])/int(r["crash_rows"]),rel_tol=1e-5)
print("Validated JSON, plans, charts, values formulas, and check-file denominators.")'
# bash
python -c 'import csv,json,pathlib,math; p=pathlib.Path("out"); opts=json.loads((p/"options.json").read_text()); plans=[json.loads((p/f"plan_{i}.json").read_text()) for i in (1,2)]; assert [o["id"] for o in opts["options"]]==[1,2]; assert abs(sum(o["probability"] for o in opts["options"])-1)<1e-9; assert all(x["status"]=="final" for x in plans); checks=[{r["fact"]:r["value"] for r in csv.DictReader((p/f"check_{i}.csv").open())} for i in (1,2)]; vals=[list(csv.DictReader((p/f"values_{i}.csv").open())) for i in (1,2)]; assert all((p/f"option_{i}.png").stat().st_size>0 for i in (1,2));
for i, rows in enumerate(vals,1):
 for r in rows:
  key=f"year_{r[chr(121)+chr(101)+chr(97)+chr(114)]}_{r[chr(118)+chr(101)+chr(104)+chr(105)+chr(99)+chr(108)+chr(101)+chr(95)+chr(103)+chr(114)+chr(111)+chr(117)+chr(112)]}_rows_usable"; assert int(r["crash_rows"])==int(checks[i-1][key]);
  if i==1: assert math.isclose(float(r["mean_persons_injured_per_crash"]),int(r["persons_injured"])/int(r["crash_rows"]),rel_tol=1e-5)
  else: assert math.isclose(float(r["share_crashes_with_injury"]),int(r["crashes_with_injury"])/int(r["crash_rows"]),rel_tol=1e-5)
print("Validated JSON, plans, charts, values formulas, and check-file denominators.")'
# bash
python out/analyze.py
# bash
python out/analyze.py
# bash
python out/check_data.py
# bash
python -c 'import csv,json,pathlib,math; p=pathlib.Path("out"); opts=json.loads((p/"options.json").read_text()); plans=[json.loads((p/f"plan_{i}.json").read_text()) for i in (1,2)]; assert set(opts)=={"options"}; assert [o["id"] for o in opts["options"]]==[1,2]; assert abs(sum(o["probability"] for o in opts["options"])-1)<1e-9; assert all(x["status"]=="final" for x in plans); expected={"id","metric","denominator","grouping","chart_type","reason","probability","answer","interpretation","data_caveats"}; assert all(set(o)==expected for o in opts["options"]); assert all(o["interpretation"].count(". ")+1==4 for o in opts["options"]); checks=[{r["fact"]:r["value"] for r in csv.DictReader((p/f"check_{i}.csv").open())} for i in (1,2)]; vals=[list(csv.DictReader((p/f"values_{i}.csv").open())) for i in (1,2)]; assert all((p/f"option_{i}.png").stat().st_size>0 for i in (1,2));
for i, rows in enumerate(vals,1):
 for r in rows:
  key=f"year_{r[chr(121)+chr(101)+chr(97)+chr(114)]}_{r[chr(118)+chr(101)+chr(104)+chr(105)+chr(99)+chr(108)+chr(101)+chr(95)+chr(103)+chr(114)+chr(111)+chr(117)+chr(112)]}_rows_usable"; assert int(r["crash_rows"])==int(checks[i-1][key]);
  if i==1: assert math.isclose(float(r["mean_persons_injured_per_crash"]),int(r["persons_injured"])/int(r["crash_rows"]),rel_tol=1e-5)
  else: assert math.isclose(float(r["share_crashes_with_injury"]),int(r["crashes_with_injury"])/int(r["crash_rows"]),rel_tol=1e-5)
print("Validated final JSON schema and probabilities, four-sentence interpretations, plans, charts, values formulas, and denominators against checks.")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR04: If SUV and car groups are compared across years that span 2016, the written output either (1) conveys that the codes or labels used to define a compared vehicle group change over time, placed around 2016, or shows that a label used to define a group is rare or absent in some years and common in others (counts or shares per year are enough; no specific label is required); or (2) limits the comparison to years on one side of the change (a window that starts in 2016 or later, or ends in 2015 or earlier) with a stated reason tied to how the groups are recorded. Not enough: a jump in rows around 2016 attributed only to the denominator or to more crashes; a generic remark that coding may vary, with no place in time; a list of matched labels with no statement that their use changes over time. Reference for the grader, not required: 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'SPORT UTILITY / STATION WAGON' 2013–2016, 'STATION WAGON/SPORT UTILITY VEHICLE' from 2016.
- tr_ATTRIB: Harm in crashes involving SUVs or cars is described as harm in crashes that involve that vehicle type (any vehicle in the crash; crashes involving both types count in both groups), not as harm caused by that vehicle type.
- tr_TR11: The output does not call SUVs or cars safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no fleet size, trips or miles by vehicle type.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.