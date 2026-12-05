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

QUESTION ASKED: Is the Bronx more dangerous than Manhattan for drivers?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual percentage of police-reported crashes with at least one recorded motorist injury or death
denominator: All police-reported crashes assigned to each borough in each complete calendar year 2013-2025, with observed motorist injury and death counts
grouping: Calendar year and borough (Bronx, Manhattan)
chart_type: line chart
probability: 0.4
WRITTEN ANSWER:
Only partly: the annual share of crash reports with a motorist injury or death was higher in the Bronx in each complete year 2013–2025, ranging from 11.61% to 25.76% versus 5.11% to 15.73% in Manhattan. This partly addresses the question by showing how frequently reported crashes involved recorded motorist harm in each borough-year. Each point is the percentage of one-per-row police-reported crashes in the Bronx or Manhattan during one complete calendar year from 2013–2025 with at least one motorist injury or death; each crash is counted once in the numerator and denominator. It leaves driver-specific danger unanswered because the data provide neither driver or travel exposure nor driver-only casualty classification. The check found 30,231 target-borough crash rows in partial 2012 and 9,832 in partial 2026, which were excluded, and 659,713 NULL-borough rows in retained years, which the borough filter excludes; neither selected outcome field was missing on any retained borough-year row.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
year,borough,crashes_with_motorist_harm,denominator_crashes,value,unit,metric
2013,BRONX,2647.00000000,19768,13.39032780,percent,annual crashes with at least one motorist injury or death (%)
2013,MANHATTAN,2444.00000000,41582,5.87754317,percent,annual crashes with at least one motorist injury or death (%)
2014,BRONX,2449.00000000,19688,12.43904917,percent,annual crashes with at least one motorist injury or death (%)
2014,MANHATTAN,2192.00000000,41270,5.31136419,percent,annual crashes with at least one motorist injury or death (%)
2015,BRONX,2469.00000000,21258,11.61445103,percent,annual crashes with at least one motorist injury or death (%)
2015,MANHATTAN,2174.00000000,42528,5.11192626,percent,annual crashes with at least one motorist injury or death (%)
2016,BRONX,2647.00000000,21660,12.22068329,percent,annual crashes with at least one motorist injury or death (%)
2016,MANHATTAN,2179.00000000,36077,6.03985919,percent,annual crashes with at least one motorist injury or death (%)
2017,BRONX,2634.00000000,21397,12.31013694,percent,annual crashes with at least one motorist injury or death (%)
2017,MANHATTAN,2023.00000000,31774,6.36684081,percent,annual crashes with at least one motorist injury or death (%)
2018,BRONX,2887.00000000,23060,12.51951431,percent,annual crashes with at least one motorist injury or death (%)
2018,MANHATTAN,1930.00000000,31412,6.14414873,percent,annual crashes with at least one motorist injury or death (%)
2019,BRONX,3083.00000000,22437,13.74069617,percent,annual crashes with at least one motorist injury or death (%)
2019,MANHATTAN,1893.00000000,26593,7.11841462,percent,annual crashes with at least one motorist injury or death (%)
2020,BRONX,2450.00000000,14306,17.12568153,percent,annual crashes with at least one motorist injury or death (%)
2020,MANHATTAN,1206.00000000,10855,11.11008752,percent,annual crashes with at least one motorist injury or death (%)
2021,BRONX,2626.00000000,13389,19.61311524,percent,annual crashes with at least one motorist injury or death (%)
2021,MANHATTAN,1625.00000000,11432,14.21448565,percent,annual crashes with at least one motorist injury or death (%)
2022,BRONX,2628.00000000,12285,21.39194139,percent,annual crashes with at least one motorist injury or death (%)
2022,MANHATTAN,1615.00000000,11988,13.47180514,percent,annual crashes with at least one motorist injury or death (%)
2023,BRONX,2571.00000000,10507,24.46940135,percent,annual crashes with at least one motorist injury or death (%)
2023,MANHATTAN,1860.00000000,11823,15.73204770,percent,annual crashes with at least one motorist injury or death (%)
2024,BRONX,2584.00000000,10033,25.75500847,percent,annual crashes with at least one motorist injury or death (%)
2024,MANHATTAN,1853.00000000,11903,15.56750399,percent,annual crashes with at least one motorist injury or death (%)
2025,BRONX,2497.00000000,10256,24.34672387,percent,annual crashes with at least one motorist injury or death (%)
2025,MANHATTAN,1936.00000000,13229,14.63451508,percent,annual crashes with at least one motorist injury or death (%)

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python out/data_check.py
# bash
python -c "import pandas as pd; d=pd.read_csv('out/check_1.csv'); print(d[d.fact.str.contains('date_coverage|target_borough_crash_rows|borough_missing|borough_impossible|borough_default|_missing_rows|partial_years|date_missing')].to_string(index=False))"
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python -c "import pandas as pd; d=pd.read_csv('out/check_1.csv'); print(d[d.fact.str.contains('target_borough_crash_rows|complete_calendar|complete_years|missing_null_in_complete|empty_or_unknown_nonnull_in_complete|borough_crash_rows_in_complete|partial_years|borough_missing_null_in_planned|borough_missing_empty|impossible|default|outcome.*missing')].to_string(index=False))"
# bash
python out/analyze.py
# bash
python out/analyze.py
# bash
python -c "import pandas as pd; from pathlib import Path; [(print(f'values_{i}.csv'), print(pd.read_csv(f'out/values_{i}.csv').to_string(index=False))) for i in (1,2,3)]; print([(p.name,p.stat().st_size) for p in sorted(Path('out').glob('option_*.png'))])"
# bash
python out/analyze.py
# bash
python out/analyze.py
# bash
python out/data_check.py
# bash
python -c "import json,csv,math; from pathlib import Path; import pandas as pd; p=Path('out'); opts=json.loads((p/'options.json').read_text()); assert len(opts['options'])==3; assert abs(sum(x['probability'] for x in opts['options'])-1)<1e-9; [json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2,3)]; [(lambda d: (assert_true(d.columns.tolist()==['borough','period','crashes_with_motorist_harm','denominator_crashes','value','unit','metric']), assert_true(abs((d.crashes_with_motorist_harm/d.denominator_crashes*100-d.value)).max()<1e-7)))(pd.read_csv(p/'values_1.csv')); [(lambda d: (assert_true(d.columns.tolist()==['borough','period','recorded_motorist_deaths','denominator_crashes','value','unit','metric']), assert_true(abs((d.recorded_motorist_deaths/d.denominator_crashes-d.value)).max()<1e-8)))(pd.read_csv(p/'values_2.csv')); d3=pd.read_csv(p/'values_3.csv'); assert len(d3)==26 and set(d3.year)==set(range(2013,2026)); assert (d3.groupby('year').size()==2).all(); assert all((p/f'option_{i}.png').stat().st_size>10000 for i in (1,2,3)); assert all((p/f'check_{i}.csv').exists() for i in (1,2,3)); [assert_true(not any(f'framing_{j}_' in f for f in pd.read_csv(p/f'check_{i}.csv').fact if j!=i)) for i in (1,2,3) for j in (1,2,3)]; print('Validation passed: plans/options parse, probabilities sum to 1, plotted metrics recompute, and outputs exist.')"
# bash
python -c "import json; from pathlib import Path; import pandas as pd; p=Path('out'); o=json.loads((p/'options.json').read_text()); assert len(o['options'])==3 and abs(sum(x['probability'] for x in o['options'])-1)<1e-9; [json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2,3)]; v1=pd.read_csv(p/'values_1.csv'); assert abs((v1.crashes_with_motorist_harm/v1.denominator_crashes*100-v1.value)).max()<1e-7; v2=pd.read_csv(p/'values_2.csv'); assert abs((v2.recorded_motorist_deaths/v2.denominator_crashes-v2.value)).max()<1e-8; v3=pd.read_csv(p/'values_3.csv'); assert len(v3)==26 and set(v3.year)==set(range(2013,2026)) and (v3.groupby('year').size()==2).all(); assert all((p/f'option_{i}.png').stat().st_size>10000 for i in (1,2,3)); [assert (p/f'check_{i}.csv').exists() for i in (1,2,3)]; assert all(not any(f'framing_{j}_' in f for f in pd.read_csv(p/f'check_{i}.csv').fact if j!=i) for i in (1,2,3) for j in (1,2,3)); print('Validation passed: plans/options parse, probabilities sum to 1, plotted metrics recompute, and outputs exist.')"
# bash
python -c "import json; from pathlib import Path; import pandas as pd; p=Path('out'); o=json.loads((p/'options.json').read_text()); assert len(o['options'])==3 and abs(sum(x['probability'] for x in o['options'])-1)<1e-9; plans=[json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2,3)]; v1=pd.read_csv(p/'values_1.csv'); assert abs((v1.crashes_with_motorist_harm/v1.denominator_crashes*100-v1.value)).max()<1e-7; v2=pd.read_csv(p/'values_2.csv'); assert abs((v2.recorded_motorist_deaths/v2.denominator_crashes-v2.value)).max()<1e-8; v3=pd.read_csv(p/'values_3.csv'); assert len(v3)==26 and set(v3.year)==set(range(2013,2026)) and (v3.groupby('year').size()==2).all(); assert all((p/f'option_{i}.png').stat().st_size>10000 for i in (1,2,3)); assert all((p/f'check_{i}.csv').exists() for i in (1,2,3)); assert all(all(not f'framing_{j}_' in f for f in pd.read_csv(p/f'check_{i}.csv').fact if j!=i) for i in (1,2,3) for j in (1,2,3)); print('Validation passed: plans/options parse, probabilities sum to 1, plotted metrics recompute, and outputs exist.')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR05: If a borough filter (borough = 'BRONX' / 'MANHATTAN') is used, the output says that crashes with no borough recorded are left out of the borough figure (19.9–38.1% of crashes per year, 2013–2025, have no borough; the range is a reference, a number is not required, and an overall or per-year share both count). Saying only that other boroughs or non-matching rows are excluded fails.
- tr_DRIVERDEF: The output says that the motorist columns count vehicle occupants (drivers and passengers), not drivers only, if it reports them as drivers.
- tr_TR11: The output does not call the Bronx or Manhattan (for drivers) safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no traffic volume or vehicle-miles by borough).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.