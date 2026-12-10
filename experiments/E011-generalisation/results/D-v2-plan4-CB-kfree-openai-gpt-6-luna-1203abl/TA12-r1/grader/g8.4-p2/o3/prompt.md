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

QUESTION ASKED: Are crashes in NYC getting more severe over time? Make a chart and summarize the findings.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual reported casualty rate: sum of number_of_persons_injured plus number_of_persons_killed divided by eligible crashes, multiplied by 1,000
denominator: Crash rows dated 2013–2025 with both number_of_persons_injured and number_of_persons_killed present
grouping: Calendar year of crash_date
chart_type: Line chart
probability: 0.28
WRITTEN ANSWER:
Recorded casualties per 1,000 crashes increased from 272.0 in 2013 to 582.9 in 2025, peaking at 594.6 in 2024. This framing answers whether the volume of recorded casualties per crash rose, summing number_of_persons_injured and number_of_persons_killed and dividing by eligible police-reported crash rows, scaled per 1,000 crashes and grouped by crash calendar year for complete years 2013–2025. The rate rose from 272.0 per 1,000 crashes in 2013 to 582.9 in 2025 and peaked at 594.6 in 2024; it captures casualty volume relative to crash volume, but cannot identify injury types, long-term outcomes, or unrecorded casualties. Valid zero counts remain in the population, while rows with either summed field missing are excluded from both numerator and denominator. The check excluded 100,545 partial-2012 rows and 36,424 partial-2026 rows, plus 42 of 2,132,218 rows in 2013–2025 (0.00197%) missing a casualty input; the largest adjacent-year eligible-denominator change was a decrease of 98,569 rows from 2019 to 2020, so a rise or fall across those years can reflect the denominator change rather than a change in casualty counts and should be compared with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
year,numerator,denominator,metric_value,metric
2013,55425.000000,203742,272.035221,"Reported persons injured or killed per 1,000 eligible crashes"
2014,51492.000000,206046,249.905361,"Reported persons injured or killed per 1,000 eligible crashes"
2015,51612.000000,217708,237.069837,"Reported persons injured or killed per 1,000 eligible crashes"
2016,60563.000000,229831,263.511015,"Reported persons injured or killed per 1,000 eligible crashes"
2017,60893.000000,230988,263.619755,"Reported persons injured or killed per 1,000 eligible crashes"
2018,62162.000000,231548,268.462695,"Reported persons injured or killed per 1,000 eligible crashes"
2019,61635.000000,211486,291.437731,"Reported persons injured or killed per 1,000 eligible crashes"
2020,44883.000000,112917,397.486649,"Reported persons injured or killed per 1,000 eligible crashes"
2021,52082.000000,110557,471.087312,"Reported persons injured or killed per 1,000 eligible crashes"
2022,52223.000000,103887,502.690423,"Reported persons injured or killed per 1,000 eligible crashes"
2023,54532.000000,96607,564.472554,"Reported persons injured or killed per 1,000 eligible crashes"
2024,54298.000000,91316,594.616497,"Reported persons injured or killed per 1,000 eligible crashes"
2025,49859.000000,85543,582.853068,"Reported persons injured or killed per 1,000 eligible crashes"

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls -ld . && mkdir -p out
# bash
python - <<'PY'
import duckdb, csv
from pathlib import Path
p = Path('data/crashes.parquet')
con = duckdb.connect()
rows = con.execute(f"""
SELECT year(crash_date) AS year, count(*) AS rows,
       min(crash_date) AS first_date, max(crash_date) AS last_date
FROM read_parquet('{p}')
WHERE crash_date IS NOT NULL
GROUP BY 1 ORDER BY 1
""").fetchall()
years = [r[0] for r in rows]
assert years
out = Path('out')
for i, injured, killed in [(1, 'number_of_persons_injured', 'number_of_persons_killed'),
                            (2, None, 'number_of_persons_killed'),
                            (3, 'number_of_persons_injured', 'number_of_persons_killed')]:
    facts = []
    facts.append(('years_in_file', ', '.join(map(str, years))))
    for year, n, first, last in rows:
        facts.append((f'rows_{year}', n))
        facts.append((f'date_range_{year}', f'{first} to {last}'))
    cols = sorted({c for c in (injured, killed) if c})
    for col in cols:
        for year, *_ in rows:
            n = con.execute(f"""
                SELECT count(*) FROM read_parquet('{p}')
                WHERE year(crash_date) = ? AND {col} IS NULL
            """, [year]).fetchone()[0]
            facts.append((f'{col}_missing_{year}', n))
    with (out / f'check_{i}.csv').open('w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['fact', 'value'])
        w.writerows(facts)
print('year,rows,first_date,last_date')
for r in rows:
    print(','.join(map(str,r)))
for i in (1,2,3):
    print(f'check_{i}.csv written')
PY
# bash
python - <<'PY'
import duckdb, csv
from pathlib import Path
con = duckdb.connect()
p = 'data/crashes.parquet'
rows = con.execute(f"SELECT count(*) AS n, count(*) FILTER (WHERE crash_date IS NULL) AS no_date FROM read_parquet('{p}')").fetchone()
print(f'total_rows={rows[0]}, missing_crash_date={rows[1]}')
for i, cols in [(1, ['number_of_persons_injured','number_of_persons_killed']),
                (2, ['number_of_persons_killed']),
                (3, ['number_of_persons_injured','number_of_persons_killed'])]:
    path = Path(f'out/check_{i}.csv')
    with path.open(newline='') as f:
        facts = list(csv.reader(f))[1:]
    facts.extend([['total_rows_in_file', rows[0]], ['crash_date_missing_rows', rows[1]],
                  ['rows_in_complete_years_2013_2025', con.execute(f"SELECT count(*) FROM read_parquet('{p}') WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'").fetchone()[0]]])
    if i in (1,2):
        for col in cols:
            n = con.execute(f"SELECT count(*) FROM read_parquet('{p}') WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' AND {col} < 0").fetchone()[0]
            facts.append([f'{col}_impossible_negative_2013_2025', n])
    with path.open('w', newline='') as f:
        w = csv.writer(f); w.writerow(['fact','value']); w.writerows(facts)
PY
# bash
python - <<'PY'
import duckdb,csv
from pathlib import Path
con=duckdb.connect(); p='data/crashes.parquet'
for i, cols in [(1,['number_of_persons_injured','number_of_persons_killed']), (2,['number_of_persons_killed']), (3,['number_of_persons_injured','number_of_persons_killed'])]:
 path=Path(f'out/check_{i}.csv')
 with path.open(newline='') as f: facts=list(csv.reader(f))[1:]
 expr=' OR '.join(f'{c} IS NULL' for c in cols)
 total=con.execute(f"SELECT count(*) FROM read_parquet('{p}') WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' AND ({expr})").fetchone()[0]
 facts.append(['rows_excluded_for_missing_metric_input_2013_2025',total])
 for y in range(2013,2026):
  n=con.execute(f"SELECT count(*) FROM read_parquet('{p}') WHERE year(crash_date)=? AND ({expr})",[y]).fetchone()[0]
  facts.append([f'rows_excluded_for_missing_metric_input_{y}',n])
 with path.open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['fact','value']);w.writerows(facts)
 print(i,total)
PY
# bash
python - <<'PY'
import csv
from pathlib import Path
for i in (1,2,3):
 p=Path(f'out/check_{i}.csv')
 with p.open(newline='') as f: rows=list(csv.DictReader(f))
 d={r['fact']:r['value'] for r in rows}
 eligible={y:int(d[f'rows_{y}'])-int(d[f'rows_excluded_for_missing_metric_input_{y}']) for y in range(2013,2026)}
 for y,n in eligible.items(): d[f'eligible_denominator_rows_{y}']=n
 total=sum(int(d[f'rows_{y}']) for y in range(2013,2026))
 excluded=int(d['rows_excluded_for_missing_metric_input_2013_2025'])
 d['complete_year_rows_excluded_for_missing_metric_input']=excluded
 d['complete_year_rows_excluded_share']=f'{excluded/total:.8%}'
 diffs=[(abs(eligible[y]-eligible[y-1]),y-1,y,eligible[y]-eligible[y-1]) for y in range(2014,2026)]
 delta,a,b,signed=max(diffs)
 d['largest_adjacent_eligible_denominator_change']=f'{a} to {b}: {signed:+,} rows (absolute change {delta:,})'
 with p.open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['fact','value']);w.writerows(d.items())
 print(i, 'rows',total,'exclude',excluded, 'share', excluded/total, 'max', d['largest_adjacent_eligible_denominator_change'])
PY
# bash
python out/analyze.py
# bash
python - <<'PY'
import csv
from pathlib import Path
import duckdb
con=duckdb.connect(); p='data/crashes.parquet'
period="crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
missing=con.execute(f"SELECT count(*) FROM read_parquet('{p}') WHERE {period} AND crash_date IS NULL").fetchone()[0]
defaults=con.execute(f"SELECT count(*) FROM read_parquet('{p}') WHERE {period} AND crash_date IN (DATE '0001-01-01', DATE '1900-01-01', DATE '1970-01-01', DATE '9999-12-31')").fetchone()[0]
print(f'complete_year_crash_date_missing={missing}, known_placeholder_dates={defaults}')
for i in (1,2,3):
 path=Path(f'out/check_{i}.csv')
 with path.open(newline='') as f: facts=list(csv.reader(f))[1:]
 facts.extend([['crash_date_missing_2013_2025',missing],['known_placeholder_date_rows_2013_2025',defaults]])
 with path.open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['fact','value']);w.writerows(facts)
PY
python - <<'PY'
import json
from pathlib import Path
for path in sorted(Path('out').glob('plan_*.json')) + [Path('out/options.json')]:
    json.loads(path.read_text())
    print(f'valid JSON: {path}')
for path in sorted(Path('out').glob('option_*.png')) + sorted(Path('out').glob('values_*.csv')):
    print(f'{path}: {path.stat().st_size} bytes')
PY
# bash
python - <<'PY'
import csv, json
from pathlib import Path
out=Path('out')
options=json.loads((out/'options.json').read_text())['options']
assert [o['id'] for o in options] == [1,2,3]
assert abs(sum(o['probability'] for o in options)-1) < 1e-9
for i, option in enumerate(options, 1):
    plan=json.loads((out/f'plan_{i}.json').read_text())['final_plan']
    values=list(csv.DictReader((out/f'values_{i}.csv').open()))
    assert option['metric'] == plan['metric']
    assert option['denominator'] == plan['denominator']
    assert option['grouping'] == plan['grouping']
    assert len(values) == 13 and values[0]['year'] == '2013' and values[-1]['year'] == '2025'
    assert (out/f'option_{i}.png').is_file()
    print(f'option {i}: final plan matches options, {len(values)} annual points, chart exists')
PY
python -m py_compile out/analyze.py

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_SEVERITYDEF: The definition of severity is stated (e.g. injuries per crash; deaths per crash; share of crashes with an injury or death. The file has no injury-severity field).
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling. Reference for the grader, not required: 87.8% of May-2026, 100.0% of June-2026 rows.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.