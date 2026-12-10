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

QUESTION ASKED: Has alcohol-related crashing gone down in NYC?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual percentage of eligible crash rows with Alcohol Involvement explicitly recorded in any contributing-factor field.
denominator: Crash rows in the year with at least one named contributing-factor value, excluding missing, blank, unspecified/unknown, and invalid numeric-like values 80 and 1.
grouping: Calendar year of crash_date.
chart_type: Line chart of annual percentages.
probability: 0.45
WRITTEN ANSWER:
Among crashes with at least one valid named contributing factor, the alcohol-recorded share rose from 1.89% in 2013 to 2.71% in 2025, rather than declining. Here an alcohol-identified crash is one police-reported row in complete calendar years 2013-2025 with a trimmed, case-insensitive Alcohol Involvement value in any of the five contributing-factor fields; the denominator includes only rows with at least one valid named factor, excluding missing, blank, unspecified/unknown, and invalid numeric-like values 80 and 1, and the share rose from 1.89% in 2013 to 2.71% in 2025 (its 2018 low was 1.34%, and its 2024 high was 2.73%). This is a defensible composition measure among crashes with named factor information, but it excludes rows without a named factor and cannot measure actual alcohol involvement or causation among all crashes. The eligible denominator fell most from 161,641 rows in 2019 to 82,890 in 2020, a drop of 78,751 rows (check_2), so a share change across those years can reflect who entered the denominator and not only a change in the alcohol-recorded numerator. The check found contributing_factor_vehicle_1 unspecified/missing in 58.6% of rows in 2013 versus 21.8% in 2017; rows with no valid named factor were excluded (119,377 in 2013 and 50,257 in 2017), as were partial 2012 and 2026 (100,545 and 36,424 rows).

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,crashes_with_alcohol_recorded,crashes_with_at_least_one_named_factor,alcohol_recorded_share_pct
2013,1593,84365,1.8882
2014,1931,97020,1.9903
2015,1928,119661,1.6112
2016,2769,165485,1.6733
2017,2675,180750,1.4799
2018,2419,180873,1.3374
2019,2247,161641,1.3901
2020,1627,82890,1.9628
2021,1787,82169,2.1748
2022,1857,78428,2.3678
2023,1846,72915,2.5317
2024,1854,67995,2.7267
2025,1705,62927,2.7095

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/check_data.py
# bash
python3 - <<'PY'
import pandas as pd
for pid in (1,2):
 d=pd.read_csv(f'out/check_{pid}.csv').set_index('fact')['value']
 print('\nCHECK',pid)
 print('ROWS',d['total_rows_in_plan_years'], 'DATES',d['file_date_min_max'])
 for y in range(2012,2027):
  print(y, d[f'rows_in_plan_population_year_{y}'], d[f'year_coverage_{y}'])
 for c in range(1,6):
  p=f'contributing_factor_vehicle_{c}'
  print('FACTOR',c, 'missing shares:', ', '.join(f'{y}:{float(d[f"{p}_missing_or_unknown_share_{y}"]):.3f}' for y in range(2012,2027)))
  strange=[]
  for key,val in d.items():
   prefix=f'{p}_recorded_value_count_year_'
   if key.startswith(prefix):
    label=key[len(prefix):].split('_',1)[1]
    if label.strip('"').isdigit() or 'Alcohol' in label or 'alcohol' in label:
     strange.append((key,val))
  print(' target/numeric label records:', strange[:15])
PY
# bash
python3 out/check_data.py
# bash
python3 - <<'PY'
import pandas as pd
for pid in (1,2):
 d=pd.read_csv(f'out/check_{pid}.csv').set_index('fact')['value']
 print('\nCHECK',pid)
 print('year total; eligible known-factor')
 for y in range(2012,2027):
  print(y, d[f'rows_in_plan_population_year_{y}'], d[f'rows_with_at_least_one_named_factor_year_{y}'])
 print('Missing/invalid share by column 2013/2017/2025:')
 for c in range(1,6):
  p=f'contributing_factor_vehicle_{c}'
  print(c, *(d[f'{p}_missing_or_unknown_share_{y}'] for y in (2013,2016,2017,2025)))
 print('numeric invalid:')
 for key,v in d.items():
  if '_invalid_value_' in key:
   print(key,v)
PY
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 - <<'PY'
import json
from pathlib import Path
import pandas as pd
out=Path('out')
plans=[json.loads((out/f'plan_{i}.json').read_text()) for i in (1,2)]
opts=json.loads((out/'options.json').read_text())['options']
assert len(opts)==2 and abs(sum(o['probability'] for o in opts)-1)<1e-12
for i in (1,2):
 check=pd.read_csv(out/f'check_{i}.csv').set_index('fact')['value']
 vals=pd.read_csv(out/f'values_{i}.csv')
 assert vals.year.tolist()==list(range(2013,2026))
 assert (out/f'option_{i}.png').stat().st_size>1000
 print(f'option {i}: {len(vals)} plotted years; first/last {vals.iloc[0].to_dict()} / {vals.iloc[-1].to_dict()}')
print('probability sum:',sum(o['probability'] for o in opts))
print('all plan/option JSON valid; charts and CSVs present')
PY

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_FACTOR: 'Alcohol Involvement' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers drink and drive.
- tr_TR06: If alcohol-related counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR15: Claims that deaths in alcohol-cited crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (2–15 per year, 2013–2025).
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.