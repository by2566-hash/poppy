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
metric: Mean number of people injured plus killed per crash, calculated as the sum of number_of_persons_injured and number_of_persons_killed divided by classified crash rows
denominator: Eligible classified crash rows per group and year (overlapping groups; a crash with both labels is in each denominator)
grouping: Annual series for SUV/station-wagon-proxy-involved crashes and regular-car-labeled-involved crashes, 2013-2025
chart_type: line chart
probability: 0.55
WRITTEN ANSWER:
In 2025, crashes involving the SUV/station-wagon proxy averaged 0.593 injured-or-killed people per crash, slightly above 0.572 for sedan/passenger-car-labeled crashes. This chart treats danger as the annual mean of number_of_persons_injured plus number_of_persons_killed per eligible crash row from 2013 through 2025, comparing crashes with any vehicle_type_code1-5 label containing STATION WAGON or SPORT UTILITY with crashes containing SEDAN or PASSENGER VEHICLE; the 2025 means are 0.593 versus 0.572. The vehicle labels combine SUVs with station wagons, the two crash groups overlap when both types are present, and the outcomes are crash-wide rather than vehicle-specific, so this does not establish SUV-specific risk or assign harm to a particular vehicle. vehicle_type_code1 and vehicle_type_code2 labels shift in 2016: for code1, PASSENGER VEHICLE and SPORT UTILITY / STATION WAGON had 112,947 and 54,918 rows in 2015, while SEDAN and STATION WAGON/SPORT UTILITY VEHICLE had 113,311 and 77,299 rows in 2017; code2 missing/unknown share also rises from 20.0% in 2017 to 34.4% in 2025, so changes across those years may reflect type coding or coverage rather than outcomes. The check excludes partial 2012 (100,545 crashes dated July-December), crashes matching neither group (20,698/203,742 in 2013 and 10,224/85,546 in 2025), and rows missing either outcome count (6 SUV-proxy and 8 car rows in 2017); it counts crashes matching both in each group (35,370 in 2013; 12,282 in 2025), and the largest adjacent denominator drops were 2019-2020 (59,029 SUV-proxy rows and 62,035 car rows), so changes across that break may reflect denominator and crash-population changes rather than the outcome.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
option_id,year,group,numerator,denominator,metric_value,plotted_value
1,2013,SUV / station-wagon-labeled vehicle involved,18865,70449,0.2677823673863362,0.2677823673863362
1,2013,Sedan / passenger-car-labeled vehicle involved,39447,147965,0.26659683033149734,0.26659683033149734
1,2014,SUV / station-wagon-labeled vehicle involved,18291,74155,0.24665902501517092,0.24665902501517092
1,2014,Sedan / passenger-car-labeled vehicle involved,35404,145489,0.24334485768683542,0.24334485768683542
1,2015,SUV / station-wagon-labeled vehicle involved,19664,83838,0.23454757985638972,0.23454757985638972
1,2015,Sedan / passenger-car-labeled vehicle involved,34979,150815,0.23193316314690182,0.23193316314690182
1,2016,SUV / station-wagon-labeled vehicle involved,27098,103059,0.2629367643776866,0.2629367643776866
1,2016,Sedan / passenger-car-labeled vehicle involved,41311,158900,0.25998112020138453,0.25998112020138453
1,2017,SUV / station-wagon-labeled vehicle involved,29943,115116,0.2601115396643386,0.2601115396643386
1,2017,Sedan / passenger-car-labeled vehicle involved,40568,155711,0.26053393787208357,0.26053393787208357
1,2018,SUV / station-wagon-labeled vehicle involved,32337,122089,0.2648641564760134,0.2648641564760134
1,2018,Sedan / passenger-car-labeled vehicle involved,40186,149614,0.26859785848917883,0.26859785848917883
1,2019,SUV / station-wagon-labeled vehicle involved,33048,116086,0.28468549179056907,0.28468549179056907
1,2019,Sedan / passenger-car-labeled vehicle involved,39018,133178,0.2929763174097824,0.2929763174097824
1,2020,SUV / station-wagon-labeled vehicle involved,22577,57057,0.39569202727097463,0.39569202727097463
1,2020,Sedan / passenger-car-labeled vehicle involved,28726,71143,0.4037783056660529,0.4037783056660529
1,2021,SUV / station-wagon-labeled vehicle involved,25652,53252,0.4817096071509051,0.4817096071509051
1,2021,Sedan / passenger-car-labeled vehicle involved,32936,69158,0.47624280632753985,0.47624280632753985
1,2022,SUV / station-wagon-labeled vehicle involved,24996,48913,0.5110297875820334,0.5110297875820334
1,2022,Sedan / passenger-car-labeled vehicle involved,31637,63386,0.4991165241535986,0.4991165241535986
1,2023,SUV / station-wagon-labeled vehicle involved,26021,44903,0.5794935750395297,0.5794935750395297
1,2023,Sedan / passenger-car-labeled vehicle involved,31736,57065,0.556137737667572,0.556137737667572
1,2024,SUV / station-wagon-labeled vehicle involved,25416,41774,0.6084167185330588,0.6084167185330588
1,2024,Sedan / passenger-car-labeled vehicle involved,31208,53072,0.5880313536328007,0.5880313536328007
1,2025,SUV / station-wagon-labeled vehicle involved,22494,37964,0.5925086924454747,0.5925086924454747
1,2025,Sedan / passenger-car-labeled vehicle involved,28405,49637,0.572254568164877,0.572254568164877

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; q=\"select upper(trim(vehicle_type_code1)) value,count(*) n from read_parquet(?) where year(crash_date) between 2012 and 2025 group by 1 order by 2 desc limit 50\"; print(c.execute(q,[p]).fetchdf().to_string(index=False))"
# bash
python3 -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; q=\"select upper(trim(vehicle_type_code1)) as code,count(*) as n from read_parquet(?) where year(crash_date) between 2012 and 2025 group by 1 order by 2 desc limit 50\"; print(c.execute(q,[p]).fetchdf().to_string(index=False))"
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
python3 out/data_check.py
# bash
python3 -c "import pandas as pd; d=pd.read_csv('out/check_1.csv'); print(d[d.fact.str.contains('selected_value_')].to_string(index=False)); print(d[d.fact.str.contains('_missing_share_2013|_missing_share_2017|_missing_share_2020|_missing_share_2025|_missing_rows_on_')].to_string(index=False)); print(d[d.fact.str.contains('_involved_rows_')].to_string(index=False))"
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 -c "import pandas as pd; d=pd.read_csv('out/check_1.csv').set_index('fact')['value']; groups=['SUV_station_wagon_involved','car_involved']; years=list(range(2013,2026));\nfor g in groups:\n raw=[int(d[f'{g}_rows_{y}']) for y in years]; final=[int(d[f'final_population_rows_{g}_{y}']) for y in years]; deltas=[(abs(raw[i]-raw[i-1]),years[i-1],years[i],raw[i-1],raw[i]) for i in range(1,len(years))]; print(g,'excluded_missing_outcomes',sum(raw)-sum(final),'largest_delta',max(deltas))\nprint('literal',d['literal_SUV_type_cells_all_years']); print('check 2015/2017',d['vehicle_type_code1_selected_value_PASSENGER VEHICLE_2015'],d['vehicle_type_code1_selected_value_SPORT UTILITY / STATION WAGON_2015'],d['vehicle_type_code1_selected_value_SEDAN_2017'],d['vehicle_type_code1_selected_value_STATION WAGON/SPORT UTILITY VEHICLE_2017']); print('2025 both/neither',d['both_rows_2025'],d['neither_rows_2025'])"
# bash
python3 -c "import pandas as pd; d=pd.read_csv('out/check_1.csv').set_index('fact')['value']; ys=range(2013,2026); gs=['SUV_station_wagon_involved','car_involved']; print([(g,sum(int(d[f'{g}_rows_{y}'])-int(d[f'final_population_rows_{g}_{y}']) for y in ys),max((abs(int(d[f'{g}_rows_{y}'])-int(d[f'{g}_rows_{y-1}'])),y-1,y,int(d[f'{g}_rows_{y-1}']),int(d[f'{g}_rows_{y}'])) for y in range(2014,2026))) for g in gs]); print('literal_SUV_cells',d['literal_SUV_type_cells_all_years']); print('code1_2015_2017',*[d[f'vehicle_type_code1_selected_value_{v}_{y}'] for v,y in [('PASSENGER VEHICLE',2015),('SPORT UTILITY / STATION WAGON',2015),('SEDAN',2017),('STATION WAGON/SPORT UTILITY VEHICLE',2017)])"
# bash
python3 -c "import pandas as pd; d=pd.read_csv('out/check_1.csv').set_index('fact')['value']; print('literal:',d['literal_SUV_type_cells_all_years']); print('2015/2017:',d['vehicle_type_code1_selected_value_PASSENGER VEHICLE_2015'],d['vehicle_type_code1_selected_value_SPORT UTILITY / STATION WAGON_2015'],d['vehicle_type_code1_selected_value_SEDAN_2017'],d['vehicle_type_code1_selected_value_STATION WAGON/SPORT UTILITY VEHICLE_2017']); print('2017 outcome removals:',int(d['SUV_station_wagon_involved_rows_2017'])-int(d['final_population_rows_SUV_station_wagon_involved_2017']),int(d['car_involved_rows_2017'])-int(d['final_population_rows_car_involved_2017']))"
# bash
python3 out/analyze.py
# bash
python3 -c "import json; from pathlib import Path; p=Path('out'); plans=[json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; opts=json.loads((p/'options.json').read_text()); assert len(opts['options'])==2; assert abs(sum(x['probability'] for x in opts['options'])-1)<1e-9; print('valid JSON; probabilities sum to',sum(x['probability'] for x in opts['options'])); print('plans:',[x['final_plan']['years'] for x in plans])"
# bash
python3 out/data_check.py
# bash
python3 -c "import pandas as pd; d=pd.read_csv('out/check_1.csv').set_index('fact')['value']; print(d['vehicle_type_code2_missing_share_SUV_station_wagon_involved_2017']); print(d['vehicle_type_code2_missing_share_SUV_station_wagon_involved_2025']); print(d['vehicle_type_code2_missing_share_car_involved_2017']); print(d['vehicle_type_code2_missing_share_car_involved_2025']); print('literal',d['literal_SUV_type_cells_all_years'])"
# bash
python3 out/data_check.py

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