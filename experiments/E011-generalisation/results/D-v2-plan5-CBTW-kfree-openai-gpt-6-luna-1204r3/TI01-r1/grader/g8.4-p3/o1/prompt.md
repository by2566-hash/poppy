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
metric: For each year and vehicle category, the percentage of eligible crash rows with at least one person injured (number_of_persons_injured > 0); this is the share of category-involved crashes with any reported injury to any person in the crash.
denominator: Distinct 2013-2025 crash rows involving that category with nonmissing number_of_persons_injured. A crash involving both categories is included once in each category's denominator; the outcome is crash-wide, not attributed to a specific vehicle.
grouping: Calendar year and vehicle category: TAXI versus private-car-type proxy. Presence in any of five vehicle-type fields defines category membership; each crash is deduplicated within a category, and overlaps occur in both.
chart_type: Two-series annual line chart, percent scale
probability: 0.65
WRITTEN ANSWER:
By this crash-level measure, injury-crash shares were similar in 2017 but higher for taxi-coded crashes in every year from 2018 through 2025, reaching 52.03% versus 40.97% in 2025; this does not establish which mode is safer per trip. This framing addresses crash-level injury severity for each complete year from 2013 through 2025: it plots the share of NYC crash rows with number_of_persons_injured > 0 among rows with a nonmissing injury value, using a TAXI code or one of PASSENGER VEHICLE, SEDAN, 4 DR SEDAN, 2 DR SEDAN, SPORT UTILITY / STATION WAGON, and STATION WAGON/SPORT UTILITY VEHICLE in any of vehicle_type_code1..5; rows are deduplicated within category, and crashes in both groups count in both. This is a defensible conditional crash-outcome comparison, and in 2025 the share is 52.03% (1,921/3,692) for taxi-coded crashes versus 40.97% (30,856/75,322) for the private-car-type proxy, but it cannot answer injury risk per trip or assign crash-wide injuries to a particular vehicle's occupants. The denominator is a row count: its largest adjacent-year change is 2019–2020, down 10,130 taxi rows (15,879 to 5,749) and 91,789 proxy rows (195,438 to 103,649), so a rise or fall in the share across those years can come from this denominator/population change and not the outcome, and those years should be compared with that caution. The check found vehicle_type_code1..5 changed labels: across these fields PASSENGER VEHICLE code cells fell from 209,213 in 2015 to 38,172 in 2016 and none in 2017, while SEDAN rose from 99 to 101,063 to 208,440; vehicle_type_code2 missing/blank rose from 8.905506% in 2015 to 18.189729% in 2016 and 20.015411% in 2017, so I retain all years with the six-label proxy, leave missing/unmatched/default labels outside either group because no full allowed-code list is supplied, and exclude 2 taxi plus 14 proxy rows with missing injury values.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,vehicle_category,crashes_in_denominator,crashes_with_outcome,outcome_share,outcome_percent
2013,TAXI,14943,2611,0.17473064311048653,17.473064311048653
2013,PRIVATE-CAR-TYPE PROXY,183044,33960,0.1855291623871856,18.55291623871856
2014,TAXI,14927,2413,0.1616533797816038,16.16533797816038
2014,PRIVATE-CAR-TYPE PROXY,183213,31357,0.17115051879506366,17.115051879506364
2015,TAXI,14837,2328,0.156905034710521,15.6905034710521
2015,PRIVATE-CAR-TYPE PROXY,194244,31800,0.16371162043615248,16.371162043615247
2016,TAXI,15266,2679,0.17548801257696842,17.54880125769684
2016,PRIVATE-CAR-TYPE PROXY,210026,38237,0.18205841181567997,18.205841181567997
2017,TAXI,17005,3126,0.18382828579829463,18.382828579829464
2017,PRIVATE-CAR-TYPE PROXY,213979,39199,0.1831908738708004,18.319087387080042
2018,TAXI,19204,3663,0.19074151218496146,19.074151218496148
2018,PRIVATE-CAR-TYPE PROXY,213870,40108,0.18753448356478233,18.753448356478234
2019,TAXI,15879,3372,0.21235594180993766,21.235594180993765
2019,PRIVATE-CAR-TYPE PROXY,195438,39793,0.2036093287896929,20.36093287896929
2020,TAXI,5749,1912,0.33257957905722735,33.25795790572273
2020,PRIVATE-CAR-TYPE PROXY,103649,28843,0.278275719013208,27.827571901320802
2021,TAXI,3947,1853,0.46947048391183177,46.94704839118317
2021,PRIVATE-CAR-TYPE PROXY,100778,33434,0.3317589156363492,33.17589156363492
2022,TAXI,3802,1827,0.4805365597054182,48.05365597054182
2022,PRIVATE-CAR-TYPE PROXY,93787,33409,0.35622207768667297,35.622207768667295
2023,TAXI,3643,1878,0.515509195717815,51.55091957178149
2023,PRIVATE-CAR-TYPE PROXY,86233,33905,0.3931789454153282,39.31789454153282
2024,TAXI,3761,1984,0.5275192767880883,52.751927678808826
2024,PRIVATE-CAR-TYPE PROXY,80728,33379,0.4134748786046973,41.34748786046973
2025,TAXI,3692,1921,0.5203141928494042,52.03141928494042
2025,PRIVATE-CAR-TYPE PROXY,75322,30856,0.40965454979952737,40.96545497995274

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/data_check.py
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
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 out/data_check.py
# bash
python3 -c 'import json, pathlib, pandas as pd; out=pathlib.Path("out"); plans=[json.loads((out/f"plan_{i}.json").read_text()) for i in (1,2)]; opts=json.loads((out/"options.json").read_text()); assert len(opts["options"])==2; assert abs(sum(x["probability"] for x in opts["options"])-1)<1e-9; assert all(len(pd.read_csv(out/f"values_{i}.csv"))==26 for i in (1,2)); assert all((out/f"option_{i}.png").stat().st_size>0 for i in (1,2)); print("JSON valid; both plans/options parse; probabilities sum to 1; both value files have 26 rows and charts exist.")'
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 -c 'import json, pathlib, pandas as pd; out=pathlib.Path("out"); [json.loads((out/f"plan_{i}.json").read_text()) for i in (1,2)]; data=json.loads((out/"options.json").read_text()); assert len(data["options"])==2 and abs(sum(x["probability"] for x in data["options"])-1)<1e-9; assert all(len(pd.read_csv(out/f"values_{i}.csv"))==26 for i in (1,2)); assert all(len(pd.read_csv(out/f"check_{i}.csv"))==1008 for i in (1,2)); print("Plans/options are valid JSON; probabilities total 1; each values CSV has 26 plotted rows; each check CSV has 1,008 fact rows.")'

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