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

DATA FACTS (pinned snapshot):
- The file covers 2012-07-01 to 2026-06-11; 2013-2025 are complete calendar years; 2026 is partial (to June 11).
- borough is NULL for about 20-38% of crashes in every year (TR05): a borough filter silently drops them.
- number_of_persons_killed is NULL in most May-2026 and all June-2026 rows (TR08); 2013-2025 killed counts have no NULLs.
- crash_time has no NULL rows. Reported crash counts (the number of crash records) fall sharply in 2020 (TR01), so a per-reported-crash rate (deaths or injuries divided by reported crashes) compared across years spanning 2020 needs a caveat. Counts of deaths or injuries by year do NOT need it (they are not affected by the reporting change), and a comparison between groups within one pooled window (e.g. day vs night) does not either (decided 2026-11-04; g5 wording after g4 failed c6 on plain death counts).
- No exposure measure exists (no traffic volume, trips, miles): counts and per-crash rates are not risk (TR11).

QUESTION ASKED: Are trucks involved in more deadly crashes than they used to be?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual share of classifiable fatal crash rows that have at least one of vehicle_type_code1 through vehicle_type_code5 containing TRUCK after trimming and uppercasing
denominator: Count of fatal crash rows in that year with at least one classifiable vehicle-type value among vehicle_type_code1 through vehicle_type_code5
grouping: Calendar year of crash_date; within each year, truck-listed versus no-truck-listed among denominator rows
chart_type: Line chart
probability: 0.42
WRITTEN ANSWER:
Partly: truck-listed crashes are 12.4% (26 of 209) of classifiable fatal-crash rows in 2025, while the largest annual share is 19.4% (48 of 248) in 2024; listing does not establish causation. Partly: across complete calendar years 2013–2025, this chart shows the share of fatal crash rows with classifiable vehicle information that list a truck—12.4% (26/209) in 2025 and a high of 19.4% (48/248) in 2024. A fatal crash means number_of_persons_killed >= 1; a row is classifiable when at least one of five vehicle_type_code fields is not NULL, blank, begins with UNK, or equals UNSPECIFIED, NOT KNOWN, NOT STATED, N/A, or NA; truck-listed means any trimmed, uppercased field contains TRUCK, and the remainder is the no-truck-listed group, so this is a composition measure rather than truck causation or a traffic-adjusted risk. The check file shows the denominator changed most between 2024 and 2025, falling by 39 rows from 248 to 209; across those years, a change in share can come from this denominator change and not from the truck-listed count, so compare the share with that caution. It excludes partial 2012 (100,545 dated crash rows, July–December) and 2026 (36,424, through June 11), 36 full-year rows with missing/unparseable killed counts, and 98 fatal rows with all five vehicle fields missing/unknown; partly missing vehicle slots remain classifiable when at least one slot has a known value.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,truck_listed_fatal_crash_rows,classifiable_fatal_crash_rows,truck_listed_share,truck_listed_share_percent,no_truck_listed_fatal_crash_rows
2013,5,267,0.018726591760299626,1.8726591760299625,262
2014,7,240,0.029166666666666667,2.9166666666666665,233
2015,4,224,0.017857142857142856,1.7857142857142858,220
2016,16,222,0.07207207207207207,7.207207207207207,206
2017,38,237,0.16033755274261605,16.033755274261605,199
2018,25,223,0.11210762331838565,11.210762331838565,198
2019,38,236,0.16101694915254236,16.10169491525424,198
2020,22,248,0.08870967741935484,8.870967741935484,226
2021,35,276,0.12681159420289856,12.681159420289855,241
2022,42,276,0.15217391304347827,15.217391304347826,234
2023,31,267,0.11610486891385768,11.610486891385769,236
2024,48,248,0.1935483870967742,19.35483870967742,200
2025,26,209,0.12440191387559808,12.440191387559809,183

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python out/checks.py
# bash
python -c "import pandas as pd; from pathlib import Path; d=pd.read_csv('out/check_1.csv').set_index('fact')['value']; ys=range(2013,2026); r={y:int(d[f'rows_with_date_year_{y}']) for y in ys}; f={y:int(d[f'valid_fatal_filter_rows_year_{y}']) for y in ys}; c={y:int(d[f'option_2_denominator_fatal_rows_with_classifiable_vehicle_code_year_{y}']) for y in ys}; print('annual rows:',r); print('fatal valid:',f); print('classifiable fatal denominator:',c); print('largest abs total-crash-row change:',max((abs(r[y]-r[y-1]),y-1,y,r[y]-r[y-1]) for y in range(2014,2026))); print('largest abs fatal-filter count change:',max((abs(f[y]-f[y-1]),y-1,y,f[y]-f[y-1]) for y in range(2014,2026))); print('largest abs classifiable fatal denominator change:',max((abs(c[y]-c[y-1]),y-1,y,c[y]-c[y-1]) for y in range(2014,2026))); print('full-years outcome missing/unparseable total:',sum(int(d[f'number_of_persons_killed_missing_or_unparseable_year_{y}']) for y in ys)); print('fatal rows codes all missing/unknown:',sum(int(d[f'option_2_fatal_rows_all_vehicle_codes_missing_or_unknown_year_{y}']) for y in ys)); print('qualifying truck fatal rows:',{y:int(d[f'option_1_population_truck_listed_fatal_rows_year_{y}']) for y in ys})"
# bash
python out/analyze.py
# bash
python -c "import duckdb; c=duckdb.connect(); df=c.execute(\"SELECT DISTINCT upper(trim(x)) AS code FROM (SELECT unnest([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5]) AS x FROM read_parquet('data/crashes.parquet') WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01') WHERE code IS NOT NULL AND (code = '' OR regexp_matches(code, 'UNKNOWN|UNSPEC|NOT KNOWN|NOT STATED|NOT LISTED|N/A|^NA$|^UNK')) ORDER BY code\").fetchall(); print(df)"
# bash
python out/analyze.py
# bash
python out/checks.py
# bash
python -c "import pandas as pd; d=pd.read_csv('out/check_2.csv').set_index('fact')['value']; ys=range(2013,2026); c={y:int(d[f'option_2_denominator_fatal_rows_with_classifiable_vehicle_code_year_{y}']) for y in ys}; m={y:int(d[f'option_2_fatal_rows_all_vehicle_codes_missing_or_unknown_year_{y}']) for y in ys}; print('denom',c); print('all five unknown',m, 'sum',sum(m.values())); print('max adjacent denominator delta',max((abs(c[y]-c[y-1]),y-1,y,c[y-1],c[y]) for y in range(2014,2026))); print('truck rows', {y:int(d[f'option_1_population_truck_listed_fatal_rows_year_{y}']) for y in ys}); print('partial rows',d['rows_with_date_year_2012'],d['rows_with_date_year_2026']); print('missing killed full years',sum(int(d[f'number_of_persons_killed_missing_or_unparseable_year_{y}']) for y in ys))"
# bash
python out/checks.py
# bash
python -c "import pandas as pd; d=pd.read_csv('out/check_2.csv').set_index('fact')['value']; print('missing date rows',d['rows_missing_crash_date_excluded_from_year_grouping']); print('2013-25 all-code unknown',sum(int(d[f'option_2_fatal_rows_all_vehicle_codes_missing_or_unknown_year_{y}']) for y in range(2013,2026))); print('unknown field counts 2013-25, all crash rows:'); print({c:sum(int(d[f'{c}_missing_unknown_or_default_year_{y}']) for y in range(2013,2026)) for c in [f'vehicle_type_code{i}' for i in range(1,6)]}); print('unknown field counts 2013-25 fatal rows:'); print({c:sum(int(d[f'{c}_missing_unknown_or_default_fatal_rows_year_{y}']) for y in range(2013,2026)) for c in [f'vehicle_type_code{i}' for i in range(1,6)]})"
# bash
python -c "import json,pandas as pd; from pathlib import Path; o=json.loads(Path('out/options.json').read_text()); assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; assert all(set(x)=={'id','metric','denominator','grouping','chart_type','reason','probability','answer','interpretation'} for x in o['options']); v1=pd.read_csv('out/values_1.csv'); v2=pd.read_csv('out/values_2.csv'); c=pd.read_csv('out/check_1.csv').set_index('fact')['value']; assert all(int(row.truck_listed_fatal_crash_rows)==int(c[f'option_1_population_truck_listed_fatal_rows_year_{row.year}']) for row in v1.itertuples()); assert all(int(row.classifiable_fatal_crash_rows)==int(c[f'option_2_denominator_fatal_rows_with_classifiable_vehicle_code_year_{row.year}']) for row in v2.itertuples()); print('JSON valid; option schema/probabilities valid; values match check-file population counts; rows:',len(v1),len(v2))"
# bash
python -c "import json,pandas as pd; from pathlib import Path; out=Path('out'); opts=json.loads((out/'options.json').read_text())['options']; assert [x['id'] for x in opts]==[1,2]; assert abs(sum(x['probability'] for x in opts)-1)<1e-9; assert all((out/f'plan_{i}.json').is_file() and (out/f'check_{i}.csv').is_file() and (out/f'values_{i}.csv').is_file() and (out/f'option_{i}.png').is_file() for i in (1,2)); a=pd.read_csv(out/'values_1.csv'); b=pd.read_csv(out/'values_2.csv'); assert a.iloc[-1]['truck_listed_fatal_crash_rows']==26; assert b.iloc[-1]['truck_listed_fatal_crash_rows']==26 and b.iloc[-1]['classifiable_fatal_crash_rows']==209; print('Final artifacts present; options JSON valid; 2025 plotted counts agree with both answers.')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR04: If truck groups are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. 'LARGE COM VEH(6 OR MORE TIRES)' in common use 2013–2016, 'BOX TRUCK' from 2016), or limits the comparison to years with one coding.
- tr_TRUCKDEF: The definition of a truck (which vehicle codes) is stated (e.g. box, tractor, dump, tanker trucks; pick-ups in or out).
- tr_TR15: Claims that truck-involved fatal crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (19–62 per year, 2013–2025).
- tr_TR07: The output does not present the open-data death counts as the official NYC toll; the written output (answer, interpretation or declared framing fields) ties them to this data in any wording (reported, recorded, police-reported crashes, in this dataset). A qualification only inside the chart image does not count.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.