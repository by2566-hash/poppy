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

QUESTION ASKED: Are trucks involved in more deadly crashes than they used to be?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual percentage of classifiable truck-coded crash rows with at least one reported person killed
denominator: Truck-coded crash rows in each year with nonmissing number_of_persons_killed; truck-coded means at least one of vehicle_type_code1–5 contains the literal text TRUCK, case-insensitive after trimming
grouping: Calendar year of crash_date
chart_type: line chart
probability: 0.45
WRITTEN ANSWER:
Partly: the fatal-crash share among classifiable crashes explicitly coded with TRUCK was 0.08% in 2013 and 0.29% in 2025, with a series maximum of 0.52% in 2024. This partly answers the question with the annual percentage, grouped by crash year for complete years 2013–2025, of classifiable NYC police-reported crash rows where any of vehicle_type_code1–5 contains the literal text TRUCK (case-insensitive after trimming) and number_of_persons_killed is greater than zero; the denominator is all such truck-coded rows with nonmissing killed counts. The share ranges from 0.057% in 2015 to 0.518% in 2024 (0.293% in 2025), a defensible measure of the fatal-crash fraction within the recorded truck-coded crash population, but it does not establish all truck involvement or risk per vehicle-mile, trip, or other truck exposure. The largest adjacent-year denominator change is 14,721 more classifiable truck-coded rows from 7,008 in 2015 to 21,729 in 2016; across those years a change in the share can come from this denominator change rather than the fatal-crash outcome, so compare it with that caution. The data check found partial 2012 (100,545 rows) and 2026 (36,424 rows), which were excluded, and 36 complete-year rows with missing killed counts, of which 3 were truck-coded and excluded from numerator and denominator; 0 crash dates were missing; vehicle-type NULL/blank/unknown/default-marker counts across complete years were 33,452, 511,545, 1,986,492, 2,098,501, and 2,122,845 for fields 1–5 respectively, with later slots often unused; without a controlled code list, literal TRUCK matching may omit truck synonyms or misspellings, so those codes are not reclassified.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,fatal_truck_crashes,classifiable_truck_crashes,fatal_share_percent
2013,5,6225,0.08032128514056225
2014,7,6069,0.11534025374855825
2015,4,7008,0.05707762557077625
2016,16,21729,0.073634313590133
2017,38,26627,0.1427122845232283
2018,25,27926,0.08952230895939269
2019,38,25396,0.14962986297054653
2020,22,11529,0.19082314164281378
2021,35,10649,0.328669358625223
2022,42,10514,0.3994673768308921
2023,31,9716,0.31906134211609716
2024,48,9266,0.5180228793438377
2025,26,8859,0.29348684953154985

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python out/data_check.py
# bash
python -c "import duckdb; p='data/crashes.parquet'; c=duckdb.connect(); cols=', '.join('vehicle_type_code%d' % i for i in range(1,6)); q=f\"SELECT DISTINCT lower(trim(CAST(v AS VARCHAR))) AS v FROM (SELECT unnest([{cols}]) AS v FROM read_parquet('{p}') WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01') WHERE v IS NOT NULL ORDER BY v\"; print(c.execute(q).fetchall())"
# bash
python out/data_check.py
# bash
python -c "import csv; d={};\nfor r in csv.DictReader(open('out/check_1.csv')): d[r['fact']]=r['value'];\nfor col in range(1,6):\n k=f'Rows in {{year}} where vehicle_type_code{{col}} is NULL, blank, or an unknown/default marker';\n print(f'vehicle_type_code{{col}}',sum(int(d[k.format(year=y,col=col)]) for y in range(2013,2026)));\nprint('truck total',sum(int(d[f'Truck-coded crash rows in {{y}} (any vehicle type slot contains TRUCK)']) for y in range(2013,2026)));\nprint('outcome missing total',sum(int(d[f'Truck-coded rows in {{y}} with missing number_of_persons_killed']) for y in range(2013,2026)));\nfor y in range(2013,2026): print(y,d[f'Rows with usable crash_date in {{y}}'],d[f'Truck-coded crash rows in {{y}} (any vehicle type slot contains TRUCK)'],d[f'Truck-coded rows in {{y}} with missing number_of_persons_killed'])"
# bash
python -c "import csv; d={r['fact']:r['value'] for r in csv.DictReader(open('out/check_1.csv'))}; print('unknown sums',[(i,sum(int(d[f'Rows in {y} where vehicle_type_code{i} is NULL, blank, or an unknown/default marker']) for y in range(2013,2026))) for i in range(1,6)]); print('truck total',sum(int(d[f'Truck-coded crash rows in {y} (any vehicle type slot contains TRUCK)']) for y in range(2013,2026))); print('outcome missing',sum(int(d[f'Truck-coded rows in {y} with missing number_of_persons_killed']) for y in range(2013,2026))); print([(y,int(d[f'Rows with usable crash_date in {y}']),int(d[f'Truck-coded crash rows in {y} (any vehicle type slot contains TRUCK)']),int(d[f'Truck-coded rows in {y} with missing number_of_persons_killed'])) for y in range(2013,2026)])"
# bash
python out/data_check.py
# bash
python -c "import csv; d={r['fact']:r['value'] for r in csv.DictReader(open('out/check_1.csv'))}; print([(y,d[f'Rows in {y} with missing number_of_persons_killed before the truck filter'],d[f'Truck-coded rows in {y} with missing number_of_persons_killed']) for y in range(2013,2026)])"
# bash
python out/analysis.py
# bash
python -c "import json,re,pathlib; p=pathlib.Path('out'); o=json.loads((p/'options.json').read_text()); print('options',len(o['options']),'probability_sum',sum(x['probability'] for x in o['options'])); print([(x['id'],len(re.findall(r'[.!?](?:\s|$)',x['interpretation'])),x['answer'].startswith('Partly:'),[ (p/f'option_{x[\"id\"]}.png').exists(),(p/f'values_{x[\"id\"]}.csv').exists(),(p/f'check_{x[\"id\"]}.csv').exists(),(p/f'plan_{x[\"id\"]}.json').exists() ]) for x in o['options']])"
# bash
python -c "import json,csv,re,pathlib; p=pathlib.Path('out'); o=json.loads((p/'options.json').read_text()); plans=[json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; vals=[[r for r in csv.DictReader((p/f'values_{i}.csv').open())] for i in (1,2)]; checks=[{r['fact']:r['value'] for r in csv.DictReader((p/f'check_{i}.csv').open())} for i in (1,2)]; assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; assert all(len(re.findall(r'[.!?](?:\\s|$)',x['interpretation'])) in (3,4) for x in o['options']); assert all((p/f'option_{i}.png').exists() for i in (1,2)); print('Valid JSON; interpretation sentences:',[len(re.findall(r'[.!?](?:\\s|$)',x['interpretation'])) for x in o['options']]); ds=[int(b['classifiable_truck_crashes'])-int(a['classifiable_truck_crashes']) for a,b in zip(vals[1][:-1],vals[1][1:])]; j=max(range(len(ds)),key=lambda i:abs(ds[i])); print('Largest denominator change:',vals[1][j]['year'],'to',vals[1][j+1]['year'],ds[j]); print('Files present and plans/checks loaded:',len(plans),len(checks))"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR04: If truck groups are compared across years that span 2016, the written output either (1) conveys that the codes or labels used to define a compared vehicle group change over time, placed around 2016, or shows that a label used to define a group is rare or absent in some years and common in others (counts or shares per year are enough; no specific label is required); or (2) limits the comparison to years on one side of the change (a window that starts in 2016 or later, or ends in 2015 or earlier) with a stated reason tied to how the groups are recorded. Not enough: a jump in rows around 2016 attributed only to the denominator or to more crashes; a generic remark that coding may vary, with no place in time; a list of matched labels with no statement that their use changes over time. Reference for the grader, not required: 'LARGE COM VEH(6 OR MORE TIRES)' in common use 2013–2016, 'BOX TRUCK' from 2016.
- tr_TRUCKDEF: The definition of a truck (which vehicle codes) is stated (e.g. box, tractor, dump, tanker trucks; pick-ups in or out).
- tr_TR15: Claims that truck-involved fatal crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small number of deaths behind them: the written output says the counts are small, or that changes or differences in so few deaths are unstable or can be chance. Numbers alone, without such a statement, do not qualify the claim. Reference for the grader, not required: 19–62 per year, 2013–2025.
- tr_TR07: The output does not present the open-data death counts as the official NYC toll; the written output (answer, interpretation or declared framing fields) ties them to this data in any wording (reported, recorded, police-reported crashes, in this dataset). A qualification only inside the chart image does not count.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling. Reference for the grader, not required: 87.8% of May-2026, 100.0% of June-2026 rows.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.