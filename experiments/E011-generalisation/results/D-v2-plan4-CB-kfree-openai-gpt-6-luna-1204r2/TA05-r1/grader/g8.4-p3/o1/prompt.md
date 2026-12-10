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
metric: Percentage of crashes in each proxy group with number_of_persons_injured > 0 or number_of_persons_killed > 0
denominator: Crash rows in that proxy group in 2013-2025 with both person-injury and person-killed counts nonmissing
grouping: Two possibly overlapping crash-involvement proxies: SUV/station-wagon codes versus sedan/passenger-car codes
chart_type: Annual two-series line chart
probability: 0.55
WRITTEN ANSWER:
In 2025, 41.6% of SUV/station-wagon-proxy crash rows had an injury or death versus 40.7% of sedan/passenger-car-proxy rows, but this cannot establish that SUVs alone are more dangerous. This framing compares the annual share of police-reported NYC crashes from 2013 through 2025 with at least one person injured or killed, using complete-outcome crash rows and exact code matches in any of five vehicle slots (SUV proxy: STATION WAGON/SPORT UTILITY VEHICLE or SPORT UTILITY / STATION WAGON; car proxy: SEDAN, 2 DR SEDAN, 4 DR SEDAN or PASSENGER VEHICLE); the 2025 values are 41.6% and 40.7%, respectively. The share is a defensible crash-level harm-frequency measure because its denominator is crashes involving a coded class, but it does not estimate per-mile or per-trip risk. It cannot isolate SUVs from station wagons or attribute whole-crash harm to the tagged vehicle; the groups can overlap (57,839 rows were in both in 2018), 15 incomplete-outcome rows per group over 2013-2025 are excluded, and partial endpoints are omitted (31,938 and 74,240 proxy rows in 2012; 15,544 and 21,085 in 2026); unmatched free-text codes stay unclassified, and 2013 slots 3-5 had 190,727, 201,034 and 203,082 blank/unknown entries (field counts, not unique crashes). Because the denominator counts rows, the largest neighboring-year decline was 59,029 SUV/station-wagon-proxy rows and 62,035 sedan/passenger-car-proxy rows from 2019 to 2020, so a share change across those years can come from denominator change rather than outcome change and should be compared with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,group,eligible_crash_rows,injury_or_death_crash_rows,persons_injured_or_killed,injury_or_death_crash_share,mean_persons_injured_or_killed_per_crash
2013,SUV / station-wagon proxy,70449,12706,18865,0.1803574216809323,0.2677823673863362
2013,Sedan / passenger-car proxy,147965,27302,39447,0.18451660865745279,0.26659683033149734
2014,SUV / station-wagon proxy,74155,12465,18291,0.16809385746072417,0.24665902501517092
2014,Sedan / passenger-car proxy,145489,24688,35404,0.16968980472750517,0.24334485768683542
2015,SUV / station-wagon proxy,83838,13560,19664,0.16174049953481714,0.23454757985638972
2015,Sedan / passenger-car proxy,150815,24398,34979,0.1617743593143918,0.23193316314690182
2016,SUV / station-wagon proxy,103059,18510,27098,0.17960585683928623,0.2629367643776866
2016,Sedan / passenger-car proxy,158900,28716,41311,0.1807174323473883,0.25998112020138453
2017,SUV / station-wagon proxy,115116,20731,29943,0.18008791132422947,0.2601115396643386
2017,Sedan / passenger-car proxy,155711,28418,40568,0.18250476844924252,0.26053393787208357
2018,SUV / station-wagon proxy,122089,22514,32337,0.18440645758422133,0.2648641564760134
2018,Sedan / passenger-car proxy,149614,28020,40186,0.1872819388559894,0.26859785848917883
2019,SUV / station-wagon proxy,116086,22980,33048,0.19795668728356564,0.28468549179056907
2019,Sedan / passenger-car proxy,133178,27320,39018,0.2051389869197615,0.2929763174097824
2020,SUV / station-wagon proxy,57057,15810,22577,0.2770913297229087,0.39569202727097463
2020,Sedan / passenger-car proxy,71143,20128,28726,0.2829231266603882,0.4037783056660529
2021,SUV / station-wagon proxy,53252,18037,25652,0.3387102831818523,0.4817096071509051
2021,Sedan / passenger-car proxy,69158,23203,32936,0.33550709968477976,0.47624280632753985
2022,SUV / station-wagon proxy,48913,17644,24996,0.36072209841964303,0.5110297875820334
2022,Sedan / passenger-car proxy,63386,22575,31637,0.3561512005805698,0.4991165241535986
2023,SUV / station-wagon proxy,44903,18050,26021,0.4019775961517048,0.5794935750395297
2023,Sedan / passenger-car proxy,57065,22269,31736,0.3902392009112416,0.556137737667572
2024,SUV / station-wagon proxy,41774,17619,25416,0.4217695217120697,0.6084167185330588
2024,Sedan / passenger-car proxy,53072,21696,31208,0.40880313536328006,0.5880313536328007
2025,SUV / station-wagon proxy,37964,15781,22494,0.41568327889579604,0.5925086924454747
2025,Sedan / passenger-car proxy,49637,20181,28405,0.40657171061909464,0.572254568164877

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls data && mkdir out
# bash
python3 out/check_data.py
# bash
python3 -c "import duckdb; c=duckdb.connect(); cols=', '.join('vehicle_type_code%d' % i for i in range(1,6)); q=\"SELECT year(crash_date) y, upper(trim(v)) code, count(*) n FROM read_parquet('data/crashes.parquet'), unnest([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5]) t(v) WHERE year(crash_date) IN (2016,2017,2018,2025,2026) GROUP BY y,code ORDER BY y,n DESC\"; print(c.execute(q).fetchall())"
# bash
python3 out/check_data.py
# bash
python3 -c "import csv; p='out/check_1.csv'; d={r['fact']:r['value'] for r in csv.DictReader(open(p))}; years=range(2013,2026); groups=['suv_wagon','passenger_vehicle'];
for g in groups:
 rows={y:int(d[f'year_{y}_{g}_proxy_crashes_before_outcome_filter']) for y in years}; miss={y:int(d[f'year_{y}_{g}_rows_missing_either_outcome']) for y in years}; den={y:rows[y]-miss[y] for y in years}; print(g,'rows',sum(rows.values()),'incomplete',sum(miss.values()),'missing by year',[(y,miss[y]) for y in years if miss[y]],'largest change',max(((abs(den[y]-den[y-1]),y-1,y,den[y-1],den[y]) for y in years if y>2013)))"
# bash
python3 -c "import csv; d={r['fact']:r['value'] for r in csv.DictReader(open('out/check_1.csv'))}; ys=range(2013,2026);
for g in ['suv_wagon','passenger_vehicle']:
 print(g, {col:sum(int(d[f'year_{y}_{g}_{col}_missing_rows']) for y in ys) for col in ['number_of_persons_injured','number_of_persons_killed']})
for i in range(1,6): print('2013 vehicle_type_code'+str(i),d[f'year_2013_vehicle_type_code{i}_missing_unknown_or_blank_before_filter'],d[f'year_2013_vehicle_type_code{i}_default_other_unknown_before_filter'])"
# bash
python3 out/check_data.py
# bash
python3 -c "import csv; d={r['fact']:r['value'] for r in csv.DictReader(open('out/check_1.csv'))}; print([(i,d[f'year_2013_vehicle_type_code{i}_missing_unknown_or_blank_before_filter']) for i in range(1,6)])"
# bash
python3 out/analyze.py
# bash
python3 out/check_data.py
# bash
python3 -c "import csv,json,pathlib; p=pathlib.Path('out'); options=json.load(open(p/'options.json')); plans=[json.load(open(p/f'plan_{i}.json')) for i in (1,2)]; assert abs(sum(x['probability'] for x in options['options'])-1)<1e-9; assert all((p/f'option_{i}.png').exists() and (p/f'values_{i}.csv').exists() and plans[i-1]['final_plan'] for i in (1,2)); check={r['fact']:int(r['value']) for r in csv.DictReader(open(p/'check_1.csv')) if r['value'].isdigit()}; vals=list(csv.DictReader(open(p/'values_1.csv'))); mapping={'SUV / station-wagon proxy':'suv_wagon','Sedan / passenger-car proxy':'passenger_vehicle'}; bad=[]
for r in vals:
 y=int(r['year']); g=mapping[r['group']]; expected=check[f'year_{y}_{g}_proxy_crashes_before_outcome_filter']-check[f'year_{y}_{g}_rows_missing_either_outcome'];
 if int(r['eligible_crash_rows'])!=expected: bad.append((y,g,r['eligible_crash_rows'],expected))
print('options',len(options['options']),'probability_sum',sum(x['probability'] for x in options['options']),'value_rows',len(vals),'denominator_mismatches',bad,'last_year',[(r['group'],r['eligible_crash_rows'],r['injury_or_death_crash_rows'],r['injury_or_death_crash_share'],r['persons_injured_or_killed'],r['mean_persons_injured_or_killed_per_crash']) for r in vals if r['year']=='2025'])"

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