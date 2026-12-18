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
metric: Share of complete-outcome crash rows with number_of_persons_injured plus number_of_persons_killed greater than zero, by group and year; complete outcome means both columns are nonmissing.
denominator: Distinct police-reported crash rows per year and group with nonmissing number_of_persons_injured and number_of_persons_killed.
grouping: Year (2013-2025) and nonexclusive vehicle-group proxy: exact TAXI code in any of vehicle_type_code1-5 versus a code containing PASSENGER VEHICLE, SEDAN, STATION WAGON, SPORT UTILITY, or SUV in any of those fields.
chart_type: Two-series line chart
probability: 0.45
WRITTEN ANSWER:
In 2025, 52.2% of taxi-coded crashes had a reported injury or death versus 41.1% of passenger-car-proxy-coded crashes, but these crash shares do not determine per-trip safety. This chart addresses whether crashes involving the recorded vehicle groups had any casualty: for each year 2013-2025 it shows the share of complete-outcome crash rows (both injury and death counts present) where their sum was greater than zero, with crashes grouped by an exact TAXI code or by a code containing PASSENGER VEHICLE, SEDAN, STATION WAGON, SPORT UTILITY, or SUV in any of five vehicle slots, once per group and with overlap allowed; passenger-car labels are only a private-car proxy. This binary crash-level measure is defensible because it compares the frequency of casualty-involved crashes, but it cannot answer per-trip safety without trip or distance exposure and does not assign a crash's casualties to an individual vehicle. The check found 16 screened rows missing injured and 28 missing killed, so rows missing either were excluded from numerator and denominator; blank or OTHER slots stayed eligible when another slot matched (code1 missing 0.58%-2.81% per year, code2 19.9%-34.4%, codes3-5 roughly 90%-99.7%), nonmatching crashes were excluded, and observed dates span Jan 1-Dec 31 in each year. Vehicle labels changed across years: vehicle_type_code1 PASSENGER VEHICLE fell from 20,889 in 2016 to zero in 2017 as SEDAN rose from 54,864 to 113,311, and vehicle_type_code2 missingness rose from 21.0% in 2019 to 30.3% in 2020, so trends may reflect recording rather than outcomes; moreover, the denominator dropped from 2019 to 2020 by 91,789 car-proxy crashes and 10,130 taxi crashes, so a change in the plotted share can also result from changed denominator composition/counts.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,vehicle_group,crashes_with_complete_outcomes,crashes_with_any_injury_or_death,share_crashes_with_injury_or_death,share_crashes_with_injury_or_death_pct
2013,Taxi-coded crash,14943,2616,0.17506525,17.50652479
2013,Passenger-car-proxy-coded crash,183044,34099,0.18628854,18.62885426
2014,Taxi-coded crash,14927,2415,0.16178737,16.17873652
2014,Passenger-car-proxy-coded crash,183213,31480,0.17182187,17.18218685
2015,Taxi-coded crash,14837,2333,0.15724203,15.72420301
2015,Passenger-car-proxy-coded crash,194244,31905,0.16425218,16.42521777
2016,Taxi-coded crash,15266,2683,0.17575003,17.57500328
2016,Passenger-car-proxy-coded crash,210026,38358,0.18263453,18.26345310
2017,Taxi-coded crash,17005,3138,0.18453396,18.45339606
2017,Passenger-car-proxy-coded crash,213976,39310,0.18371219,18.37121920
2018,Taxi-coded crash,19201,3668,0.19103172,19.10317171
2018,Passenger-car-proxy-coded crash,213864,40236,0.18813826,18.81382561
2019,Taxi-coded crash,15879,3378,0.21273380,21.27337994
2019,Passenger-car-proxy-coded crash,195439,39912,0.20421717,20.42171726
2020,Taxi-coded crash,5749,1918,0.33362324,33.36232388
2020,Passenger-car-proxy-coded crash,103650,28960,0.27940183,27.94018331
2021,Taxi-coded crash,3947,1859,0.47099063,47.09906258
2021,Passenger-car-proxy-coded crash,100778,33579,0.33319772,33.31977217
2022,Taxi-coded crash,3802,1827,0.48053656,48.05365597
2022,Passenger-car-proxy-coded crash,93790,33539,0.35759676,35.75967587
2023,Taxi-coded crash,3643,1881,0.51633269,51.63326928
2023,Passenger-car-proxy-coded crash,86234,34028,0.39460074,39.46007375
2024,Taxi-coded crash,3761,1989,0.52884871,52.88487104
2024,Passenger-car-proxy-coded crash,80730,33491,0.41485198,41.48519757
2025,Taxi-coded crash,3692,1926,0.52166847,52.16684724
2025,Passenger-car-proxy-coded crash,75320,30968,0.41115242,41.11524164

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
pwd && ls
# bash
mkdir out
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 -c 'import csv,json,pathlib; p=pathlib.Path("out"); o=json.load(open(p/"options.json")); assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; assert len(o["options"])==2; print("options JSON valid; probability sum:",sum(x["probability"] for x in o["options"]));
for i in (1,2):
 d=list(csv.DictReader(open(p/f"values_{i}.csv"))); assert len(d)==26; assert (p/f"option_{i}.png").stat().st_size>10000; last=[r for r in d if r["year"]=="2025"]; print("option",i,"2025:",[(r["vehicle_group"],r.get("casualties_per_crash",r.get("share_crashes_with_injury_or_death_pct"))) for r in last]);
for i in (1,2): json.load(open(p/f"plan_{i}.json"));
for i in (1,2):
 d={r["fact"]:r["value"] for r in csv.DictReader(open(p/f"check_{i}.csv"))}; print("option",i,"denominator drops 2019-20: taxi",int(d["taxi_complete_outcome_crash_rows_2019"])-int(d["taxi_complete_outcome_crash_rows_2020"]),"car",int(d["car_proxy_complete_outcome_crash_rows_2019"])-int(d["car_proxy_complete_outcome_crash_rows_2020"]))'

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