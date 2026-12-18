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
metric: Percentage of police-reported crashes with at least one recorded motorist injury or death
denominator: All police-reported crashes assigned to the Bronx or Manhattan in complete calendar years 2013-2025, with both motorist injury and death counts observed
grouping: Borough (Bronx, Manhattan), pooled across 2013-2025
chart_type: bar chart
probability: 0.35
WRITTEN ANSWER:
Only partly: in complete calendar years 2013–2025, 15.53% of Bronx crash reports and 7.73% of Manhattan crash reports recorded at least one motorist injury or death. This partly addresses the question by comparing the recorded frequency of crash reports involving motorist harm, rather than a driver's risk. Each observation is one police-reported crash in the Bronx or Manhattan during complete calendar years 2013–2025; the numerator is crashes with at least one recorded motorist injury or death, and the denominator is all crashes with both fields observed, with each crash counted once. It leaves driver-specific danger unanswered because there are no driver or travel-exposure denominators and the motorist fields may include occupants other than drivers. The check found 30,231 target-borough crash rows in partial 2012 and 9,832 in partial 2026, which were excluded, and 659,713 NULL-borough rows in retained years, which the borough filter excludes; the selected outcome fields had 0 missing values, so none were dropped for that reason.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
borough,period,crashes_with_motorist_harm,denominator_crashes,value,unit,metric
BRONX,2013-2025,34172.00000000,220044,15.52962135,percent,crashes with at least one motorist injury or death (%)
MANHATTAN,2013-2025,24930.00000000,322466,7.73104761,percent,crashes with at least one motorist injury or death (%)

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