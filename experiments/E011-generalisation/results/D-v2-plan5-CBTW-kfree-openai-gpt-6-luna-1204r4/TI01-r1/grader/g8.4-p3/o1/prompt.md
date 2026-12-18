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
metric: Share of eligible police-reported crash rows with at least one person injured or killed (number_of_persons_injured > 0 or number_of_persons_killed > 0)
denominator: Eligible crash rows with nonmissing injury and death counts in each calendar year and vehicle-involvement group
grouping: Taxi only; passenger-car-type only; both taxi and passenger-car-type in the same crash
chart_type: Annual line chart of crash-row shares
probability: 0.65
WRITTEN ANSWER:
In 2025, 59.4% of taxi-only crash rows versus 41.0% of passenger-car-type-only crash rows involved an injury or death, but these crash-level shares cannot establish which type of trip is safer. This answers only the crash-level part of the question: the 2013-2025 chart compares the yearly share of crash rows with at least one person injured or killed, and in 2025 the share was 59.4% (1,150/1,937) for taxi-only crashes versus 41.0% (30,191/73,564) for passenger-car-type-only crashes. Each denominator is the eligible rows in that year; taxi means a TAXI code, passenger-car-type means PASSENGER VEHICLE, SEDAN, 2 DR SEDAN, 4 DR SEDAN, SPORT UTILITY / STATION WAGON, or STATION WAGON/SPORT UTILITY VEHICLE, matched case-insensitively in any of five vehicle-code fields, with both-type crashes grouped separately, making this a defensible crash-severity comparison. It cannot answer per-trip safety because the file has no trip exposure, passenger-car-type codes do not establish private ownership, and injury counts are not assigned to a particular vehicle; vehicle_type_code1 shifted from PASSENGER VEHICLE (112,947 rows in 2015, 0 in 2017) to SEDAN (56 in 2015, 113,309 in 2017), code1 missing/unknown fell from 2.66% to 0.58% over 2015-2017, and code2 missing/unknown rose from 21.02% in 2019 to 30.26% in 2020 before filtering (18.98% to 27.59% among selected-type rows), so these year-to-year changes may reflect recording as well as outcomes; both label forms were retained and rows were retained when any slot identified a target type. The check found 2,132,218 total 2013-2025 crash rows, of which 142,033 (6.66%) had no selected type and were excluded; among the 1,990,185 selected-type rows, 16 lacked injury counts and 28 lacked death counts, so rows missing either outcome were excluded, while missing values in other vehicle slots did not remove rows (code2 was missing/unknown in 424,392/1,990,185 rows); checked group denominators fell from 2019 to 2020 by 85,367 passenger-car-type-only rows, 3,708 taxi-only rows, and 6,422 both-type rows, so measured-share changes can also reflect denominator/population shifts.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,group,eligible_crash_rows,outcome_crash_rows,outcome_share,metric
2013,Taxi only,6289,1539,0.2447129909,Share of crashes with at least one person injured or killed
2013,Passenger-car-type only,174390,33022,0.1893571879,Share of crashes with at least one person injured or killed
2013,Both taxi and passenger-car-type,8654,1077,0.1244511209,Share of crashes with at least one person injured or killed
2014,Taxi only,6509,1446,0.2221539407,Share of crashes with at least one person injured or killed
2014,Passenger-car-type only,174795,30511,0.1745530479,Share of crashes with at least one person injured or killed
2014,Both taxi and passenger-car-type,8418,969,0.1151104775,Share of crashes with at least one person injured or killed
2015,Taxi only,6482,1374,0.2119716137,Share of crashes with at least one person injured or killed
2015,Passenger-car-type only,185889,30946,0.1664756925,Share of crashes with at least one person injured or killed
2015,Both taxi and passenger-car-type,8355,959,0.1147815679,Share of crashes with at least one person injured or killed
2016,Taxi only,5811,1326,0.2281879195,Share of crashes with at least one person injured or killed
2016,Passenger-car-type only,200570,37001,0.1844792342,Share of crashes with at least one person injured or killed
2016,Both taxi and passenger-car-type,9455,1357,0.1435219461,Share of crashes with at least one person injured or killed
2017,Taxi only,6430,1513,0.2353032659,Share of crashes with at least one person injured or killed
2017,Passenger-car-type only,203399,37685,0.1852762305,Share of crashes with at least one person injured or killed
2017,Both taxi and passenger-car-type,10575,1625,0.1536643026,Share of crashes with at least one person injured or killed
2018,Taxi only,7260,1744,0.2402203857,Share of crashes with at least one person injured or killed
2018,Passenger-car-type only,201923,38312,0.1897356913,Share of crashes with at least one person injured or killed
2018,Both taxi and passenger-car-type,11941,1924,0.1611255339,Share of crashes with at least one person injured or killed
2019,Taxi only,5852,1609,0.2749487355,Share of crashes with at least one person injured or killed
2019,Passenger-car-type only,185411,38142,0.2057159500,Share of crashes with at least one person injured or killed
2019,Both taxi and passenger-car-type,10027,1769,0.1764236561,Share of crashes with at least one person injured or killed
2020,Taxi only,2144,866,0.4039179104,Share of crashes with at least one person injured or killed
2020,Passenger-car-type only,100044,27908,0.2789572588,Share of crashes with at least one person injured or killed
2020,Both taxi and passenger-car-type,3605,1052,0.2918169209,Share of crashes with at least one person injured or killed
2021,Taxi only,1714,871,0.5081680280,Share of crashes with at least one person injured or killed
2021,Passenger-car-type only,98545,32591,0.3307220052,Share of crashes with at least one person injured or killed
2021,Both taxi and passenger-car-type,2233,988,0.4424540976,Share of crashes with at least one person injured or killed
2022,Taxi only,1760,907,0.5153409091,Share of crashes with at least one person injured or killed
2022,Passenger-car-type only,91745,32618,0.3555289117,Share of crashes with at least one person injured or killed
2022,Both taxi and passenger-car-type,2042,920,0.4505386876,Share of crashes with at least one person injured or killed
2023,Taxi only,1768,1022,0.5780542986,Share of crashes with at least one person injured or killed
2023,Passenger-car-type only,84358,33168,0.3931814410,Share of crashes with at least one person injured or killed
2023,Both taxi and passenger-car-type,1875,859,0.4581333333,Share of crashes with at least one person injured or killed
2024,Taxi only,1900,1113,0.5857894737,Share of crashes with at least one person injured or killed
2024,Passenger-car-type only,78867,32614,0.4135316419,Share of crashes with at least one person injured or killed
2024,Both taxi and passenger-car-type,1861,876,0.4707146695,Share of crashes with at least one person injured or killed
2025,Taxi only,1937,1150,0.5937016004,Share of crashes with at least one person injured or killed
2025,Passenger-car-type only,73564,30191,0.4104045457,Share of crashes with at least one person injured or killed
2025,Both taxi and passenger-car-type,1755,776,0.4421652422,Share of crashes with at least one person injured or killed

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analysis.py
# bash
python3 out/analysis.py
# bash
python3 out/check_data.py
# bash
python3 -c "print(142033/2132218)"
# bash
python3 -c "import json; p=json.load(open('out/options.json')); assert len(p['options']) == 2; assert abs(sum(o['probability'] for o in p['options'])-1)<1e-9; print('valid JSON; option count:', len(p['options']), 'probability total:', sum(o['probability'] for o in p['options']))"
# bash
python3 -c "import csv,json,pathlib; out=pathlib.Path('out'); [json.load(open(out/f'plan_{i}.json')) for i in (1,2)]; options=json.load(open(out/'options.json'))['options']; assert len(options)==2 and abs(sum(x['probability'] for x in options)-1)<1e-9; [(list(csv.DictReader(open(out/f'values_{i}.csv')))) for i in (1,2)]; assert all((out/f'option_{i}.png').stat().st_size>0 for i in (1,2)); print('Validated plans/options JSON, 39 plotted rows per option, and both chart files.')"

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