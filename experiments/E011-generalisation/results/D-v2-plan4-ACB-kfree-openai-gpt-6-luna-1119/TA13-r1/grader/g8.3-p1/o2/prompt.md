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

QUESTION ASKED: Which ZIP code in NYC has the worst crash problem?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Sum of number_of_persons_injured, the reported number of people injured per crash row.
denominator: None; report the total number of recorded injured people per ZIP, not a rate.
grouping: ZIP code as a five-digit text value.
chart_type: Horizontal bar chart, top 15 ZIP codes by sum of reported people injured.
probability: 0.3
WRITTEN ANSWER:
This data answers only part of the question: ZIP 11207 has the highest included total of reported injuries (13,254 people), while the data cannot determine which ZIP has the highest injury risk per exposure. This data answers the question only partly: it cannot identify which ZIP has the worst injury risk, but the included crashes in ZIP 11207 have the largest recorded injury total, 13,254 people. The chart ranks the top 15 five-digit numeric ZIP groups by the sum of number_of_persons_injured from 2012-07-01 through 2026-06-11; rows with missing injury values are excluded, and the sum is not a rate. This is a defensible measure of total recorded human harm, but it does not adjust for residents, traffic, road miles, or other exposure; 2012 (July–December) and 2026 (January–June 11) are partial, while 2013–2025 are full calendar years. The check found 691,703 of 2,269,187 rows (30.48%) had missing, placeholder, or malformed ZIPs and no default ZIPs, so they were excluded; additionally, 11 of 1,577,484 valid-ZIP rows (0.0007%) lacked an injury value and were excluded, leaving 1,577,473 rows in the summed population.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
rank,zip_code,metric,value
1,11207,Recorded people injured (sum of number_of_persons_injured),13254.0
2,11236,Recorded people injured (sum of number_of_persons_injured),10054.0
3,11203,Recorded people injured (sum of number_of_persons_injured),9475.0
4,11212,Recorded people injured (sum of number_of_persons_injured),8579.0
5,11226,Recorded people injured (sum of number_of_persons_injured),7979.0
6,11208,Recorded people injured (sum of number_of_persons_injured),7954.0
7,11234,Recorded people injured (sum of number_of_persons_injured),7451.0
8,11434,Recorded people injured (sum of number_of_persons_injured),6701.0
9,11233,Recorded people injured (sum of number_of_persons_injured),6512.0
10,11385,Recorded people injured (sum of number_of_persons_injured),5856.0
11,11101,Recorded people injured (sum of number_of_persons_injured),5833.0
12,11206,Recorded people injured (sum of number_of_persons_injured),5706.0
13,11368,Recorded people injured (sum of number_of_persons_injured),5400.0
14,11210,Recorded people injured (sum of number_of_persons_injured),5389.0
15,11213,Recorded people injured (sum of number_of_persons_injured),5360.0

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python - <<'PY'
import duckdb, csv, json
from pathlib import Path

p = Path('data/crashes.parquet')
out = Path('out')
con = duckdb.connect()
con.execute("CREATE VIEW crashes AS SELECT crash_date, zip_code, number_of_persons_injured, number_of_persons_killed FROM read_parquet(?)", [str(p)])
# Only the columns named by these plans are inspected. A usable ZIP is a non-placeholder five-digit code.
zip_expr = "trim(CAST(zip_code AS VARCHAR))"
valid_zip = f"({zip_expr} ~ '^[0-9]{{5}}$' AND {zip_expr} NOT IN ('00000','99999'))"
years = con.execute("SELECT year(crash_date) AS yr, min(crash_date) AS first_date, max(crash_date) AS last_date, count(*) AS rows FROM crashes GROUP BY yr ORDER BY yr").fetchall()
print('YEAR_COVERAGE', years)
for opt, outcome in [(1, None), (2, 'number_of_persons_injured'), (3, 'number_of_persons_killed')]:
    rows = []
    def add(f, v): rows.append((f, str(v)))
    add('year_coverage_first_last_and_row_count', json.dumps([{'year': int(y), 'first_date': str(a), 'last_date': str(b), 'rows': int(n), 'partial_calendar_year': str(a) != f'{int(y)}-01-01' or str(b) != f'{int(y)}-12-31'} for y,a,b,n in years]))
    # Filter column diagnostic evaluated before ZIP filter, for every year.
    zip_diag = con.execute(f"""SELECT year(crash_date), count(*) FILTER (WHERE zip_code IS NULL OR lower({zip_expr}) IN ('', 'unknown', 'unk', 'n/a', 'na', 'null', 'none', 'unspecified') OR {zip_expr} !~ '^[0-9]{{5}}$' OR {zip_expr} IN ('00000','99999')) AS missing_or_invalid, count(*) FILTER (WHERE {zip_expr} IN ('00000','99999')) AS default_zip FROM crashes GROUP BY 1 ORDER BY 1""").fetchall()
    add('zip_missing_invalid_and_default_by_year_before_zip_filter', json.dumps([{'year': int(y), 'missing_or_invalid': int(m), 'default_zip': int(d)} for y,m,d in zip_diag]))
    # Actual analysis population/year counts; for outcome plans, missing outcome rows are excluded.
    condition = valid_zip + (f' AND {outcome} IS NOT NULL' if outcome else '')
    yr_counts = con.execute(f"SELECT year(crash_date), count(*) FROM crashes WHERE {condition} GROUP BY 1 ORDER BY 1").fetchall()
    add('population_rows_total', con.execute(f"SELECT count(*) FROM crashes WHERE {condition}").fetchone()[0])
    add('population_rows_by_year', json.dumps([{'year': int(y), 'rows': int(n)} for y,n in yr_counts]))
    # Grouping-column diagnostics are on actual population; always report usable ZIP grouping cells plus top-code/default pileups.
    group_diag = con.execute(f"""SELECT count(*) AS population_rows, count(*) FILTER (WHERE zip_code IS NULL OR lower({zip_expr}) IN ('', 'unknown', 'unk', 'n/a', 'na', 'null', 'none', 'unspecified') OR {zip_expr} !~ '^[0-9]{{5}}$') AS missing_or_invalid_zip_in_population, count(*) FILTER (WHERE {zip_expr} IN ('00000','99999')) AS default_zip_in_population FROM crashes WHERE {condition}""").fetchone()
    add('zip_grouping_missing_invalid_and_default_in_population', json.dumps({'population_rows': int(group_diag[0]), 'missing_or_invalid': int(group_diag[1]), 'default_zip': int(group_diag[2])}))
    if outcome:
        # Count missing values on rows surviving the ZIP filter, before applying the outcome-missing exclusion.
        missing_total = con.execute(f"SELECT count(*) FROM crashes WHERE {valid_zip} AND {outcome} IS NULL").fetchone()[0]
        missing_by_year = con.execute(f"SELECT year(crash_date), count(*) FROM crashes WHERE {valid_zip} AND {outcome} IS NULL GROUP BY 1 ORDER BY 1").fetchall()
        add(f'{outcome}_missing_rows_in_valid_zip_rows', missing_total)
        add(f'{outcome}_missing_rows_by_year_in_valid_zip_rows', json.dumps([{'year': int(y), 'rows': int(n)} for y,n in missing_by_year]))
    with (out / f'check_{opt}.csv').open('w', newline='') as f:
        w = csv.writer(f); w.writerow(['fact','value']); w.writerows(rows)
PY
# bash
python - <<'PY'
import duckdb, csv, json
from pathlib import Path
p = Path('data/crashes.parquet').resolve()
out = Path('out')
con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, zip_code, number_of_persons_injured, number_of_persons_killed FROM read_parquet('{p}')")
zip_expr = "trim(CAST(zip_code AS VARCHAR))"
valid_zip = f"({zip_expr} ~ '^[0-9]{{5}}$' AND {zip_expr} NOT IN ('00000','99999'))"
years = con.execute("SELECT year(crash_date) AS yr, min(crash_date) AS first_date, max(crash_date) AS last_date, count(*) AS rows FROM crashes GROUP BY yr ORDER BY yr").fetchall()
print('YEAR_COVERAGE', years)
for opt, outcome in [(1, None), (2, 'number_of_persons_injured'), (3, 'number_of_persons_killed')]:
    rows = []
    def add(f, v): rows.append((f, str(v)))
    add('year_coverage_first_last_and_row_count', json.dumps([{'year': int(y), 'first_date': str(a), 'last_date': str(b), 'rows': int(n), 'partial_calendar_year': str(a) != f'{int(y)}-01-01' or str(b) != f'{int(y)}-12-31'} for y,a,b,n in years]))
    zip_diag = con.execute(f"SELECT year(crash_date), count(*) FILTER (WHERE zip_code IS NULL OR lower({zip_expr}) IN ('', 'unknown', 'unk', 'n/a', 'na', 'null', 'none', 'unspecified') OR {zip_expr} !~ '^[0-9]{{5}}$' OR {zip_expr} IN ('00000','99999')) AS missing_or_invalid, count(*) FILTER (WHERE {zip_expr} IN ('00000','99999')) AS default_zip FROM crashes GROUP BY 1 ORDER BY 1").fetchall()
    add('zip_missing_invalid_and_default_by_year_before_zip_filter', json.dumps([{'year': int(y), 'missing_or_invalid': int(m), 'default_zip': int(d)} for y,m,d in zip_diag]))
    condition = valid_zip + (f' AND {outcome} IS NOT NULL' if outcome else '')
    yr_counts = con.execute(f"SELECT year(crash_date), count(*) FROM crashes WHERE {condition} GROUP BY 1 ORDER BY 1").fetchall()
    add('population_rows_total', con.execute(f"SELECT count(*) FROM crashes WHERE {condition}").fetchone()[0])
    add('population_rows_by_year', json.dumps([{'year': int(y), 'rows': int(n)} for y,n in yr_counts]))
    group_diag = con.execute(f"SELECT count(*) AS population_rows, count(*) FILTER (WHERE zip_code IS NULL OR lower({zip_expr}) IN ('', 'unknown', 'unk', 'n/a', 'na', 'null', 'none', 'unspecified') OR {zip_expr} !~ '^[0-9]{{5}}$') AS missing_or_invalid_zip_in_population, count(*) FILTER (WHERE {zip_expr} IN ('00000','99999')) AS default_zip_in_population FROM crashes WHERE {condition}").fetchone()
    add('zip_grouping_missing_invalid_and_default_in_population', json.dumps({'population_rows': int(group_diag[0]), 'missing_or_invalid': int(group_diag[1]), 'default_zip': int(group_diag[2])}))
    if outcome:
        missing_total = con.execute(f"SELECT count(*) FROM crashes WHERE {valid_zip} AND {outcome} IS NULL").fetchone()[0]
        missing_by_year = con.execute(f"SELECT year(crash_date), count(*) FROM crashes WHERE {valid_zip} AND {outcome} IS NULL GROUP BY 1 ORDER BY 1").fetchall()
        add(f'{outcome}_missing_rows_in_valid_zip_rows', missing_total)
        add(f'{outcome}_missing_rows_by_year_in_valid_zip_rows', json.dumps([{'year': int(y), 'rows': int(n)} for y,n in missing_by_year]))
    with (out / f'check_{opt}.csv').open('w', newline='') as f:
        w = csv.writer(f); w.writerow(['fact','value']); w.writerows(rows)
PY
# bash
python - <<'PY'
import csv, json
from pathlib import Path
for i in (1,2,3):
    with Path(f'out/check_{i}.csv').open() as f: d={r['fact']:r['value'] for r in csv.DictReader(f)}
    zips=json.loads(d['zip_missing_invalid_and_default_by_year_before_zip_filter'])
    missing=sum(x['missing_or_invalid'] for x in zips)
    raw=sum(x['missing_or_invalid']+x['default_zip'] for x in zips)
    total=sum(x['rows'] for x in json.loads(d['year_coverage_first_last_and_row_count']))
    pop=json.loads(d['population_rows_by_year'])
    diff=max(((abs(b['rows']-a['rows']),a['year'],b['year'],b['rows']-a['rows']) for a,b in zip(pop,pop[1:])),default=None)
    print(i,'total rows',total,'zip missing-invalid',missing,'share',missing/total,'population',int(d['population_rows_total']),'largest adjacent population-row delta',diff)
    for key in ('number_of_persons_injured_missing_rows_in_valid_zip_rows','number_of_persons_killed_missing_rows_in_valid_zip_rows'):
        if key in d:
            print(key,d[key],'share among zip-valid',int(d[key])/(total-missing))
PY
# bash
python out/analyze.py
# bash
python - <<'PY'
import json, csv
from pathlib import Path
out=Path('out')
opts=json.loads((out/'options.json').read_text())['options']
assert abs(sum(x['probability'] for x in opts)-1) < 1e-9
for o in opts:
    json.loads((out/f"plan_{o['id']}.json").read_text())
    with (out/f"values_{o['id']}.csv").open() as f:
        values=list(csv.DictReader(f))
    assert len(values)==15 and int(values[0]['rank'])==1
    assert Path(out/f"option_{o['id']}.png").exists()
    print(o['id'], o['answer'])
print('JSON, probabilities, plan files, plotted rows, and chart files verified.')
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
- tr_ZIPMISS: The output says that crashes with no ZIP code recorded (31.0% of crashes, 2013–2025) are left out of the ZIP ranking.
- tr_TR11: The output does not call a ZIP code safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no population, area, traffic volume or road length by ZIP).
- tr_TR15: Claims comparing deaths between ZIP codes (e.g. 'the deadliest ZIP') are qualified by the small counts (17–49 deaths per ZIP over all of 2013–2025 among the five ZIPs with the most crashes).
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.