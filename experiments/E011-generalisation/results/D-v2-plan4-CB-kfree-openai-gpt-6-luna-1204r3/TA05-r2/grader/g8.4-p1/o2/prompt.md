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
metric: annual mean number_of_persons_injured per eligible crash (including crashes with zero injured people)
denominator: per-year crash rows in the applicable vehicle group with a nonmissing number_of_persons_injured value
grouping: year and mutually exclusive SUV-coded versus regular-car-coded crash groups
chart_type: line chart
probability: 0.37
WRITTEN ANSWER:
SUV-coded crashes averaged fewer injured people per crash through 2021 but slightly more from 2022 onward, reaching 0.551 versus 0.538 in 2025. For each complete observed year from 2013–2025, the chart plots the mean number_of_persons_injured per crash, including zeros; SUV-coded means at least one of the five vehicle type codes matches SUV or SPORT UTILITY and none matches SEDAN or PASSENGER VEHICLE, while regular-car-coded reverses those criteria, other vehicle types may also be present, and the denominator is group crash rows with a reported injury count. The mean is lower for SUV-coded crashes through 2021 and slightly higher from 2022–2025; it captures crash-level injury burden, but does not establish per-mile/trip risk or attribute injuries to a specific vehicle or driver. The check found no missing/default crash dates, excluded partial 2012 (100,545 rows) and 2026 (36,424 rows), and found vehicle-code missing/unknown counts of 33,276 in slot 1, 510,622 in slot 2, and 1,986,478–2,122,844 in slots 3–5; rows were kept when any slot matched despite missing/unknown/OTHER in other slots, while 439,505 mixed-class crashes (20.6%), 197,881 neither-recognized crashes (9.3%), and 13 matched crashes missing the injury count were excluded. The largest adjacent-year denominator drops were 2019–2020: 29,754 SUV-coded crashes (62,261 to 32,507) and 32,760 regular-car-coded crashes (79,352 to 46,592), so changes across that break can reflect a shift in the number and mix of crashes as well as injury burden.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,vehicle_group,numerator,denominator_crashes,metric_value,unit
2013,Regular-car-coded crashes,29427,112595,0.2613526356,people per crash
2013,SUV-coded crashes,8896,35079,0.2535990194,people per crash
2014,Regular-car-coded crashes,25899,109058,0.2374791395,people per crash
2014,SUV-coded crashes,8821,37724,0.2338299226,people per crash
2015,Regular-car-coded crashes,24948,110406,0.2259659801,people per crash
2015,SUV-coded crashes,9676,43429,0.2228004329,people per crash
2016,Regular-car-coded crashes,26629,106966,0.2489482639,people per crash
2016,SUV-coded crashes,12441,51126,0.2433399836,people per crash
2017,Regular-car-coded crashes,24726,98859,0.2501137984,people per crash
2017,SUV-coded crashes,14113,58266,0.2422167302,people per crash
2018,Regular-car-coded crashes,23604,91777,0.2571886202,people per crash
2018,SUV-coded crashes,15730,64254,0.2448096617,people per crash
2019,Regular-car-coded crashes,22353,79352,0.2816942232,people per crash
2019,SUV-coded crashes,16363,62261,0.2628129969,people per crash
2020,Regular-car-coded crashes,17388,46592,0.3731971154,people per crash
2020,SUV-coded crashes,11258,32507,0.3463254068,people per crash
2021,Regular-car-coded crashes,20490,47525,0.4311415045,people per crash
2021,SUV-coded crashes,13220,31620,0.4180898166,people per crash
2022,Regular-car-coded crashes,20665,44872,0.4605321804,people per crash
2022,SUV-coded crashes,14039,30404,0.4617484542,people per crash
2023,Regular-car-coded crashes,21095,41329,0.5104164146,people per crash
2023,SUV-coded crashes,15395,29169,0.5277863485,people per crash
2024,Regular-car-coded crashes,21254,38951,0.5456599317,people per crash
2024,SUV-coded crashes,15429,27658,0.5578494468,people per crash
2025,Regular-car-coded crashes,20080,37356,0.5375307849,people per crash
2025,SUV-coded crashes,14151,25684,0.5509655817,people per crash

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/check_data.py
# bash
python3 -c 'import csv; d={r["fact"]:r["value"] for r in csv.DictReader(open("out/check_1.csv"))}; years=list(range(2013,2026)); keys=["both_SUV-_and_car-coded","neither_recognized"]; print("partial-year rows",d["year.2012.rows_all_crashes"],d["year.2026.rows_all_crashes"]); print("comparison rows",d["population.comparison_rows_before_outcome_missing_filter"],"usable",d["population.comparison_rows_after_outcome_missing_filter"]); print("unclassified totals",*[sum(int(d[f"year.{y}.rows_{k}"]) for y in years) for k in keys]); print("whole population share excluded",(sum(int(d[f"year.{y}.rows_{k}"]) for y in years for k in keys))/int(d["population.rows_in_complete_years_all_crashes"])); rows={y:int(d[f"year.{y}.rows_comparison_usable_total"]) for y in years}; diffs=[(abs(rows[b]-rows[a]),a,b,rows[b]-rows[a]) for a,b in zip(years,years[1:])]; print("largest adjacent total denom change",max(diffs)); print("SUV and car deltas",int(d["year.2020.rows_comparison_usable_SUV_coded"])-int(d["year.2019.rows_comparison_usable_SUV_coded"]),int(d["year.2020.rows_comparison_usable_regular_car_coded"])-int(d["year.2019.rows_comparison_usable_regular_car_coded"])); print("group row totals",*[sum(int(d[f"year.{y}.rows_comparison_usable_{g}"]) for y in years) for g in ["SUV_coded","regular_car_coded"]]); print("missing outcome share",int(d["population.comparison_rows_dropped_for_missing_outcome"])/int(d["population.comparison_rows_before_outcome_missing_filter"]))'
# bash
python3 -c 'import csv; d={r["fact"]:r["value"] for r in csv.DictReader(open("out/check_1.csv"))}; ys=range(2013,2026); n=int(d["population.rows_in_complete_years_all_crashes"]); forgroup=lambda k:sum(int(d[f"year.{y}.rows_{k}"]) for y in ys); print("total",n,"both",forgroup("both_SUV-_and_car-coded"),forgroup("both_SUV-_and_car-coded")/n,"neither",forgroup("neither_recognized"),forgroup("neither_recognized")/n); print([(i,int(d[f"column.vehicle_type_code{i}.rows_missing_or_unknown"]),int(d[f"column.vehicle_type_code{i}.rows_missing_or_unknown"])/n,int(d[f"column.vehicle_type_code{i}.rows_OTHER_default"])) for i in range(1,6)])'
# bash
python3 out/analyze.py
# bash
python3 -m py_compile out/check_data.py out/analyze.py && python3 -c 'import csv,json,pathlib; out=pathlib.Path("out"); plans=[json.loads((out/f"plan_{i}.json").read_text()) for i in (1,2,3)]; opts=json.loads((out/"options.json").read_text()); assert abs(sum(x["probability"] for x in opts["options"])-1)<1e-9; assert [x["id"] for x in opts["options"]]==[1,2,3]; assert all(x["final_plan"]["metric"]==opts["options"][x["id"]-1]["metric"] for x in plans); assert all(len(list(csv.DictReader((out/f"values_{i}.csv").open())))==26 for i in (1,2,3)); assert all((out/f"option_{i}.png").stat().st_size>0 for i in (1,2,3)); print("Validated plan/options JSON, probability sum, 26 plotted rows per option, chart files, and Python syntax.")'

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