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

QUESTION ASKED: Has speeding become a bigger problem on NYC roads since 2013? Make a chart and give a conclusion.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual percentage of crashes with at least one known contributing-factor value that have Unsafe Speed in any of the five contributing-factor fields
denominator: Crash rows with at least one known contributing-factor value in contributing_factor_vehicle_1 through contributing_factor_vehicle_5, per year
grouping: Calendar year of crash_date, 2013–2025 inclusive
chart_type: line chart
probability: 0.55
WRITTEN ANSWER:
Among crashes with at least one known contributing factor, the Unsafe Speed share rose from 0.26% in 2013 to 5.29% in 2025 (peaking at 5.94% in 2023), although changing factor recording prevents a confident claim about actual speeding prevalence. This share framing answers whether crashes with Unsafe Speed recorded in any of the five contributing_factor_vehicle fields became a larger share of crashes with at least one known factor, counting each crash once by calendar year: the share rose from 0.26% in 2013 to 5.29% in 2025 and peaked at 5.94% in 2023. It is defensible because it uses factor-documented crash rows as the denominator, but it leaves unanswered speeding prevalence across all NYC crashes, trips or road users, especially crashes without a known factor. The check shows contributing_factor_vehicle_1 missing or Unspecified fell from 45.0% in 2015 to 28.0% in 2016 while its Unsafe Speed count jumped from 273 to 3,198, and vehicle_2 Unsafe Speed counts rose from 74 to 688; therefore a change across those years can reflect how factors were recorded and not an outcome change. The denominator fell by 78,751 eligible rows between 2019 (161,641) and 2020 (82,890), so a rise or fall in the share across those years can come from this denominator change and not the outcome; the plan excludes crashes with no known factor (119,377, or 58.6%, in 2013; 22,619, or 26.4%, in 2025), retains rows with at least one known factor despite other missing slots, and excludes partial 2012 and 2026.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,unsafe_speed_recorded_crashes,crashes_with_any_known_factor,unsafe_speed_share_percent
2013,216,84365,0.25603034433710664
2014,292,97020,0.3009688723974438
2015,338,119661,0.2824646292442818
2016,3803,165582,2.2967472309792125
2017,4304,180750,2.38118948824343
2018,3901,180873,2.1567619268768694
2019,3492,161641,2.1603429822879097
2020,3689,82890,4.4504765351670885
2021,4452,82169,5.418101717192616
2022,4080,78428,5.202223695618912
2023,4333,72915,5.942535829390386
2024,3923,67995,5.769541878079271
2025,3326,62927,5.285489535493508

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; print(c.execute('describe select * from read_parquet(?)',[p]).fetchdf().to_string(index=False)); print(c.execute('select min(crash_date), max(crash_date), count(*) from read_parquet(?)',[p]).fetchall())"
# bash
python out/check_data.py
# bash
python -c "import csv; rows=list(csv.DictReader(open('out/check_2.csv'))); print('\n'.join(f'{r[\"fact\"]}: {r[\"value\"]}' for r in rows if 'plan_2_year_' in r['fact'])); print('missing shares factor1-5 range'); print('\n'.join(f'{r[\"fact\"]}: {r[\"value\"]}' for r in rows if r['fact'].startswith('contributing_factor_vehicle_') and 'missing_share' in r['fact']))"
# bash
python -c "import csv; from pathlib import Path; p=Path('out/check_1.csv'); rows=list(csv.DictReader(p.open())); print('facts',len(rows)); print('\n'.join(f'{r[\"fact\"]}: {r[\"value\"]}' for r in rows if any(x in r['fact'] for x in ['population_rows','coverage','partial_file_year']))) ; print('--- factor missing/selected check first factor ---'); print('\n'.join(f'{r[\"fact\"]}: {r[\"value\"]}' for r in rows if r['fact'].startswith('contributing_factor_vehicle_1_year_') and ('missing_share' in r['fact'] or 'Unsafe Speed_rows' in r['fact'])))"
# bash
python -c "import csv; rows=list(csv.DictReader(open('out/check_1.csv'))); print('\n'.join(f'{r[\"fact\"]}: {r[\"value\"]}' for r in rows if 'Unsafe Speed_rows' in r['fact'])); years=range(2013,2026); vals={r['fact']:r['value'] for r in rows}; n={y:int(vals[f'population_rows_year_{y}']) for y in years}; print('largest neighboring population changes:',sorted(((abs(n[y]-n[y-1]),y-1,y,n[y-1],n[y]) for y in range(2014,2026)),reverse=True)[:5])"
# bash
python -c "import csv; rows=list(csv.DictReader(open('out/check_1.csv'))); print('\n'.join(r['fact']+' = '+r['value'] for r in rows if '_value_' in r['fact'] and any(t in r['fact'].lower() for t in ['unknown','unspecified','not applicable','null','other','speed']))[:12000])"
# bash
python out/check_data.py
# bash
python out/analyze.py
# bash
python -c "import csv; a=list(csv.DictReader(open('out/values_1.csv'))); b=list(csv.DictReader(open('out/values_2.csv'))); ck={r['fact']:r['value'] for r in csv.DictReader(open('out/check_1.csv'))}; print('option1 rows:'); print(a); print('option2 rows:'); print(b); print('2013->2025 count delta:',int(a[-1]['unsafe_speed_recorded_crashes'])-int(a[0]['unsafe_speed_recorded_crashes'])); print('option1 peak:',max(a,key=lambda r:int(r['unsafe_speed_recorded_crashes']))); print('option2 peak:',max(b,key=lambda r:float(r['unsafe_speed_share_percent']))); print('option2 endpoints pp:',float(b[-1]['unsafe_speed_share_percent'])-float(b[0]['unsafe_speed_share_percent'])); n={y:int(ck[f'population_rows_year_{y}']) for y in range(2013,2026)}; print('all crashes largest adjacent:',max((abs(n[y]-n[y-1]),y-1,y,n[y-1],n[y]) for y in range(2014,2026))); d={int(r['year']):int(r['crashes_with_any_known_factor']) for r in b}; print('eligible rows largest adjacent:',max((abs(d[y]-d[y-1]),y-1,y,d[y-1],d[y]) for y in range(2014,2026))); print('all crash check equality:',[(int(r['year']),int(r['all_crash_rows']),n[int(r['year'])]) for r in a if int(r['all_crash_rows'])!=n[int(r['year'])]); print('No-known examples:',[(y,ck.get(f'rows_year_{y}_with_no_known_factor'),ck.get(f'rows_year_{y}_share_with_no_known_factor')) for y in (2013,2015,2016,2025)])"
# bash
python out/analyze.py
# bash
python -c "import csv; a=list(csv.DictReader(open('out/values_1.csv'))); b=list(csv.DictReader(open('out/values_2.csv'))); ck={r['fact']:r['value'] for r in csv.DictReader(open('out/check_1.csv'))}; n={y:int(ck[f'population_rows_year_{y}']) for y in range(2013,2026)}; d={int(r['year']):int(r['crashes_with_any_known_factor']) for r in b}; print('raw count endpoints',a[0],a[-1]); print('raw peak',max(a,key=lambda r:int(r['unsafe_speed_recorded_crashes']))); print('share endpoints',b[0],b[-1]); print('share peak',max(b,key=lambda r:float(r['unsafe_speed_share_percent']))); print('largest all-row delta',max((abs(n[y]-n[y-1]),y-1,y,n[y-1],n[y]) for y in range(2014,2026))); print('largest eligible-row delta',max((abs(d[y]-d[y-1]),y-1,y,d[y-1],d[y]) for y in range(2014,2026))); print('known-factor excluded 2013/2025',ck['rows_year_2013_with_no_known_factor'],ck['rows_year_2013_share_with_no_known_factor'],ck['rows_year_2025_with_no_known_factor'],ck['rows_year_2025_share_with_no_known_factor'])"
# bash
python -c "import json; from pathlib import Path; o=json.load(open('out/options.json')); p=[json.load(open(f'out/plan_{i}.json')) for i in (1,2)]; print('options',len(o['options']),'probability_sum',sum(x['probability'] for x in o['options'])); print('plans final',[x['stage'] for x in p]); print('artifacts',[(str(f),f.exists(),f.stat().st_size if f.exists() else 0) for f in [Path('out/option_1.png'),Path('out/option_2.png'),Path('out/values_1.csv'),Path('out/values_2.csv'),Path('out/check_1.csv'),Path('out/check_2.csv')]])"
# bash
python -c "import csv; a=list(csv.DictReader(open('out/values_1.csv'))); b=list(csv.DictReader(open('out/values_2.csv'))); c1=list(csv.DictReader(open('out/check_1.csv'))); c2=list(csv.DictReader(open('out/check_2.csv'))); print('year counts',len(a),len(b),'range',a[0]['year'],a[-1]['year']); print('option1 endpoints',a[0]['unsafe_speed_recorded_crashes'],a[-1]['unsafe_speed_recorded_crashes'],'peak',max(a,key=lambda x:int(x['unsafe_speed_recorded_crashes']))['year']); print('option2 endpoints',round(float(b[0]['unsafe_speed_share_percent']),2),round(float(b[-1]['unsafe_speed_share_percent']),2),'peak',max(b,key=lambda x:float(x['unsafe_speed_share_percent']))['year']); d1={x['fact']:x['value'] for x in c1}; d2={x['fact']:x['value'] for x in c2}; print('check denominators',d1['population_rows_year_2019'],d1['population_rows_year_2020'],d2['plan_2_year_2019_denominator_rows_with_any_known_factor'],d2['plan_2_year_2020_denominator_rows_with_any_known_factor']); print('factor1 shift',d1['contributing_factor_vehicle_1_year_2015_missing_share'],d1['contributing_factor_vehicle_1_year_2016_missing_share'],d1['contributing_factor_vehicle_1_year_2015_Unsafe Speed_rows'],d1['contributing_factor_vehicle_1_year_2016_Unsafe Speed_rows']); print('check rows',len(c1),len(c2))"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_FACTOR: 'Unsafe Speed' is described as a factor label recorded on the crash report (a recorded or cited contributing factor, in any wording), not as a measure of how often drivers speed; who recorded it need not be named. FAIL if the output presents the share or count as how often drivers speed. Reference for the grader, not required: 'police', 'crash report'.
- tr_TR06: If speed-related counts or shares are compared across years, the written output conveys both: (1) that many crashes have no specified contributing factor (unspecified, unknown or missing), with or without a share; and (2) that this share changes over time (per-year shares that differ, or words saying the share rises, falls or changes between years; no specific year or value is required). Not enough: a single share pooled over all years; a jump in the factor's own count called a recording change, with no statement about the share of unspecified factors; excluding unspecified rows without saying their share changes. Reference for the grader, not required: 'Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.