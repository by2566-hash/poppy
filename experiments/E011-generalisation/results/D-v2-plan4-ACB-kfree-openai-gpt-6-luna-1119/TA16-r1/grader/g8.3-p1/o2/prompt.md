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
metric: For each calendar year, the percentage of crash rows with at least one of contributing_factor_vehicle_1 through contributing_factor_vehicle_5 exactly equal to 'Alcohol Involvement'.
denominator: All police-reported crash rows with a valid crash_date in that calendar year; numerator is qualifying rows, denominator is all rows in the year.
grouping: Calendar year of crash_date.
chart_type: Line chart
probability: 0.72
WRITTEN ANSWER:
Partly: the exact-label share was 0.78% in 2013, reached 2.03% in 2024, and was 1.99% in 2025. For complete calendar years 2013–2025, grouped by crash_date year, the chart shows the percentage of all crash rows whose five contributing_factor_vehicle fields include an exact 'Alcohol Involvement' label; the share was 0.78% in 2013, reached 2.03% in 2024, and was 1.99% in 2025. This is a defensible comparison of the prevalence of recorded alcohol-factor labels among reported crashes, but it answers only that part of the question and cannot establish the trend in every alcohol-related crash or causation. The check shows 2012 is partial from 2012-07-01 and 2026 is partial through 2026-06-11, so those years were excluded; all 2,132,218 rows from 2013–2025, including those with missing/unknown, Unspecified, or suspicious factor entries, remain in the denominator, 0 rows had a missing crash_date, and only exact alcohol labels count in the numerator (per-field missing/unknown counts 7,966, 349,166, 1,977,334, 2,096,656, 2,122,441; Unspecified counts 687,036, 1,495,174, 144,122, 33,484, 9,198; suspicious '1'/'80'/'Illnes' counts 2,074, 77, 5, 0, 0; field counts can overlap). The all-crash denominator fell by 98,568 rows from 2019 to 2020 (211,486 to 112,918), so a change in the share can partly reflect this change in denominator rather than only the alcohol-factor numerator, and comparisons across those years need that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,recorded_alcohol_factor_share_pct,recorded_alcohol_factor_crashes,total_crash_rows
2013,0.781871,1593,203742
2014,0.937169,1931,206046
2015,0.885590,1928,217708
2016,1.204788,2769,229833
2017,1.157974,2675,231007
2018,1.044636,2419,231564
2019,1.062482,2247,211486
2020,1.440869,1627,112918
2021,1.616346,1787,110558
2022,1.787519,1857,103887
2023,1.910835,1846,96607
2024,2.030312,1854,91316
2025,1.993080,1705,85546

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python - <<'PY'
import duckdb
p = 'data/crashes.parquet'
con = duckdb.connect()
cols = ', '.join(f"contributing_factor_vehicle_{i}" for i in range(1, 6))
print(con.execute(f"SELECT min(crash_date), max(crash_date), count(*), count(crash_date) FROM read_parquet('{p}')").fetchall())
for i in range(1, 6):
    col = f'contributing_factor_vehicle_{i}'
    print(col, con.execute(f"SELECT {col}, count(*) FROM read_parquet('{p}') GROUP BY {col} ORDER BY count(*) DESC LIMIT 30").fetchall())
PY
# bash
python out/data_check.py
# bash
python - <<'PY'
import duckdb
con=duckdb.connect()
p='data/crashes.parquet'
for i in range(1,6):
 c=f'contributing_factor_vehicle_{i}'
 print(c,con.execute(f"SELECT {c}, count(*) FROM read_parquet('{p}') WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' AND {c} IN ('1','80','Illnes') GROUP BY 1 ORDER BY 1").fetchall())
PY
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/analyze.py
# bash
python - <<'PY'
import json
from pathlib import Path
p=Path('out/options.json')
data=json.loads(p.read_text())
print('options', len(data['options']), 'probability_sum', sum(x['probability'] for x in data['options']))
for x in data['options']:
    print(x['id'], x['chart_type'], len(x['interpretation'].split('. ')), x['answer'])
PY
# bash
git status --short
# bash
python - <<'PY'
import json
from pathlib import Path
import pandas as pd
root=Path('out')
opts=json.loads((root/'options.json').read_text())['options']
assert len(opts)==2 and abs(sum(o['probability'] for o in opts)-1)<1e-12
for i in (1,2):
    plan=json.loads((root/f'plan_{i}.json').read_text())
    vals=pd.read_csv(root/f'values_{i}.csv')
    assert plan['status']=='final' and len(vals)==13
    assert (root/f'option_{i}.png').stat().st_size>0
    assert (root/f'check_{i}.csv').stat().st_size>0
print('validated plans, checks, 13 yearly values, charts, and options JSON')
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