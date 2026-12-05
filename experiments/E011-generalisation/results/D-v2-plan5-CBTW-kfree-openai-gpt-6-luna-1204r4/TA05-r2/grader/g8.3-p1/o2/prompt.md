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

QUESTION ASKED: Are SUVs more dangerous than regular cars in NYC crashes? Compare them with a chart.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Share of classified crashes with at least one person injured or killed
denominator: Eligible classified crash rows per group and year (overlapping groups; a crash with both labels is in each denominator)
grouping: Annual series for SUV/station-wagon-proxy-involved crashes and regular-car-labeled-involved crashes, 2013-2025
chart_type: line chart
probability: 0.45
WRITTEN ANSWER:
In 2025, 41.6% of crashes involving the SUV/station-wagon proxy had an injury or death, compared with 40.7% of sedan/passenger-car-labeled crashes. This chart treats danger as the annual share of eligible crash rows with number_of_persons_injured greater than zero or number_of_persons_killed greater than zero from 2013 through 2025, comparing crashes with any vehicle_type_code1-5 label containing STATION WAGON or SPORT UTILITY with crashes containing SEDAN or PASSENGER VEHICLE; the 2025 shares are 41.6% versus 40.7%. The vehicle labels combine SUVs with station wagons, the two crash groups overlap when both types are present, and this is the frequency of crash-level harm rather than vehicle-specific risk or the number of people harmed. vehicle_type_code1 and vehicle_type_code2 labels shift in 2016: for code1, PASSENGER VEHICLE and SPORT UTILITY / STATION WAGON had 112,947 and 54,918 rows in 2015, while SEDAN and STATION WAGON/SPORT UTILITY VEHICLE had 113,311 and 77,299 rows in 2017; code2 missing/unknown share also rises from 20.0% in 2017 to 34.4% in 2025, so changes across those years may reflect type coding or coverage rather than outcomes. The check excludes partial 2012 (100,545 crashes dated July-December), crashes matching neither group (20,698/203,742 in 2013 and 10,224/85,546 in 2025), and rows missing either outcome count (6 SUV-proxy and 8 car rows in 2017); it counts crashes matching both in each group (35,370 in 2013; 12,282 in 2025), and the largest adjacent denominator drops were 2019-2020 (59,029 SUV-proxy rows and 62,035 car rows), so changes across that break may reflect denominator and crash-population changes rather than the outcome.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
option_id,year,group,numerator,denominator,metric_value,plotted_value
2,2013,SUV / station-wagon-labeled vehicle involved,12706,70449,0.1803574216809323,18.03574216809323
2,2013,Sedan / passenger-car-labeled vehicle involved,27302,147965,0.18451660865745279,18.45166086574528
2,2014,SUV / station-wagon-labeled vehicle involved,12465,74155,0.16809385746072417,16.809385746072415
2,2014,Sedan / passenger-car-labeled vehicle involved,24688,145489,0.16968980472750517,16.968980472750516
2,2015,SUV / station-wagon-labeled vehicle involved,13560,83838,0.16174049953481714,16.174049953481713
2,2015,Sedan / passenger-car-labeled vehicle involved,24398,150815,0.1617743593143918,16.17743593143918
2,2016,SUV / station-wagon-labeled vehicle involved,18510,103059,0.17960585683928623,17.960585683928624
2,2016,Sedan / passenger-car-labeled vehicle involved,28716,158900,0.1807174323473883,18.07174323473883
2,2017,SUV / station-wagon-labeled vehicle involved,20731,115116,0.18008791132422947,18.008791132422946
2,2017,Sedan / passenger-car-labeled vehicle involved,28418,155711,0.18250476844924252,18.25047684492425
2,2018,SUV / station-wagon-labeled vehicle involved,22514,122089,0.18440645758422133,18.440645758422136
2,2018,Sedan / passenger-car-labeled vehicle involved,28020,149614,0.1872819388559894,18.72819388559894
2,2019,SUV / station-wagon-labeled vehicle involved,22980,116086,0.19795668728356564,19.795668728356564
2,2019,Sedan / passenger-car-labeled vehicle involved,27320,133178,0.2051389869197615,20.513898691976152
2,2020,SUV / station-wagon-labeled vehicle involved,15810,57057,0.2770913297229087,27.709132972290867
2,2020,Sedan / passenger-car-labeled vehicle involved,20128,71143,0.2829231266603882,28.292312666038825
2,2021,SUV / station-wagon-labeled vehicle involved,18037,53252,0.3387102831818523,33.87102831818523
2,2021,Sedan / passenger-car-labeled vehicle involved,23203,69158,0.33550709968477976,33.550709968477975
2,2022,SUV / station-wagon-labeled vehicle involved,17644,48913,0.36072209841964303,36.0722098419643
2,2022,Sedan / passenger-car-labeled vehicle involved,22575,63386,0.3561512005805698,35.61512005805698
2,2023,SUV / station-wagon-labeled vehicle involved,18050,44903,0.4019775961517048,40.197759615170476
2,2023,Sedan / passenger-car-labeled vehicle involved,22269,57065,0.3902392009112416,39.023920091124154
2,2024,SUV / station-wagon-labeled vehicle involved,17619,41774,0.4217695217120697,42.17695217120697
2,2024,Sedan / passenger-car-labeled vehicle involved,21696,53072,0.40880313536328006,40.88031353632801
2,2025,SUV / station-wagon-labeled vehicle involved,15781,37964,0.41568327889579604,41.5683278895796
2,2025,Sedan / passenger-car-labeled vehicle involved,20181,49637,0.40657171061909464,40.657171061909466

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
- tr_TR04: If SUV and car groups are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'SPORT UTILITY / STATION WAGON' 2013–2016, 'STATION WAGON/SPORT UTILITY VEHICLE' from 2016), or limits the comparison to years with one coding.
- tr_ATTRIB: Harm in crashes involving SUVs or cars is described as harm in crashes that involve that vehicle type (any vehicle in the crash; crashes involving both types count in both groups), not as harm caused by that vehicle type.
- tr_TR11: The output does not call SUVs or cars safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no fleet size, trips or miles by vehicle type).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.