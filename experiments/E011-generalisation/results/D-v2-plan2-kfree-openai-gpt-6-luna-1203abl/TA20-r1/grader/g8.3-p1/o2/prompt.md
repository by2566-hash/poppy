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

QUESTION ASKED: Which streets in Manhattan are the most dangerous? Make a chart suitable for a news report.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: sum of number_of_persons_killed (known reported persons killed)
denominator: known reported persons killed in the selected Manhattan crash records; a count, not a rate
grouping: trimmed on_street_name; NULL, blank, or recognized unknown/default tokens are one 'Street not recorded' group
chart_type: horizontal bar chart of the top 10 named streets plus the Street not recorded group
probability: 0.42
WRITTEN ANSWER:
Across complete 2013–2025 records, 3 Avenue leads named Manhattan streets with 14 reported deaths; 1 Avenue, 8 Avenue, and Broadway each have 11, and the Street not recorded group also totals 11. Among one-row-per-crash records whose borough is upper/space-trimmed to Manhattan, this sums non-NULL number_of_persons_killed values across complete calendar years 2013–2025, grouped by trimmed on_street_name; NULLs, blanks, and recognized unknown/default tokens form a separate 'Street not recorded' category, shown beside the top 10 named streets. 3 Avenue has 14 known reported deaths; 1 Avenue, 8 Avenue, Broadway, and the Street not recorded group each have 11, showing cumulative fatality burden rather than exposure-adjusted danger and not resolving consistent street segments. The initial all-years check found 348,485 rows and partial 2012 (20,720 rows) and 2026 (5,299 rows), so those boundary years were excluded and 322,466 rows from 2013–2025 remain. The final-period check found 69,574 NULL and one blank street name (69,575, or 21.6%), retained as a separate group, and zero recognized unknown/default tokens; 6 rows (0.002%) have a NULL death value, which the sum omits rather than treating as zero, and impossible street names cannot be validated without a reference list.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
rank,street_group,group_type,metric_value
1,3 AVENUE,Named street,14
2,1 AVENUE,Named street,11
3,8 AVENUE,Named street,11
4,BROADWAY,Named street,11
5,AMSTERDAM AVENUE,Named street,10
6,WEST STREET,Named street,10
7,7 AVENUE,Named street,9
8,2 AVENUE,Named street,8
9,11 AVENUE,Named street,6
10,5 AVENUE,Named street,6
,Street not recorded,Street not recorded,11

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python - <<'PY'
import duckdb, csv
from pathlib import Path
p = Path('data/crashes.parquet')
out = Path('out')
con = duckdb.connect()
con.execute("CREATE VIEW crashes AS SELECT crash_date, borough, on_street_name FROM read_parquet(?)", [str(p)])
placeholder = "lower(trim(on_street_name)) IN ('unknown','unk','unspecified','not known','n/a','na','none','null','missing','no street name','')"
for ident in (1, 2):
    facts = []
    cols = 'crash_date, borough, on_street_name' + (', number_of_persons_killed' if ident == 2 else '')
    # Manhattan is the planned population; only the columns required by that plan are read.
    con.execute(f"CREATE OR REPLACE TEMP VIEW scoped AS SELECT {cols} FROM read_parquet(?) WHERE borough = 'Manhattan'", [str(p)])
    years = con.execute("SELECT year(crash_date) AS year, count(*) AS rows, min(crash_date) AS first_date, max(crash_date) AS last_date FROM scoped GROUP BY 1 ORDER BY 1").fetchall()
    facts.append(('population_rows_total', str(sum(r[1] for r in years))))
    for year, n, first, last in years:
        facts.append((f'population_rows_{year}', str(n)))
        facts.append((f'coverage_{year}', f'{first} to {last}; ' + ('full calendar-year date range' if str(first) == f'{year}-01-01' and str(last) == f'{year}-12-31' else 'partial calendar-year date range')))
    # Counts of missing/sentinel group values; keep those records as an explicit group.
    missing = con.execute(f"SELECT count(*) FILTER (WHERE on_street_name IS NULL) AS nulls, count(*) FILTER (WHERE on_street_name IS NOT NULL AND trim(on_street_name) = '') AS blanks, count(*) FILTER (WHERE on_street_name IS NOT NULL AND {placeholder}) AS placeholders FROM scoped").fetchone()
    facts.extend([('on_street_name_null', str(missing[0])), ('on_street_name_blank', str(missing[1])), ('on_street_name_unknown_or_default', str(missing[2]))])
    # Borough is the population filter; all scoped rows therefore have an exact Manhattan value.
    facts.append(('borough_missing_in_population', '0 (population requires borough exactly Manhattan)'))
    if ident == 2:
        killed_missing = con.execute("SELECT count(*) FROM scoped WHERE number_of_persons_killed IS NULL").fetchone()[0]
        facts.append(('number_of_persons_killed_missing', str(killed_missing)))
    with (out / f'check_{ident}.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['fact', 'value'])
        writer.writerows(facts)
    print(f'check_{ident}: {len(facts)} facts')
    for fact, value in facts:
        print(f'{fact}: {value}')
PY
# bash
python - <<'PY'
import duckdb, csv
from pathlib import Path
out = Path('out')
con = duckdb.connect()
placeholder = "lower(trim(on_street_name)) IN ('unknown','unk','unspecified','not known','n/a','na','none','null','missing','no street name')"
for ident in (1, 2):
    facts = []
    cols = 'crash_date, borough, on_street_name' + (', number_of_persons_killed' if ident == 2 else '')
    con.execute(f"CREATE OR REPLACE TEMP VIEW scoped AS SELECT {cols} FROM read_parquet('data/crashes.parquet') WHERE borough = 'Manhattan'")
    years = con.execute("SELECT year(crash_date) AS year, count(*) AS rows, min(crash_date) AS first_date, max(crash_date) AS last_date FROM scoped GROUP BY 1 ORDER BY 1").fetchall()
    facts.append(('population_rows_total', str(sum(r[1] for r in years))))
    for year, n, first, last in years:
        facts.append((f'population_rows_{year}', str(n)))
        facts.append((f'coverage_{year}', f'{first} to {last}; ' + ('full calendar-year date range' if str(first) == f'{year}-01-01' and str(last) == f'{year}-12-31' else 'partial calendar-year date range')))
    missing = con.execute(f"SELECT count(*) FILTER (WHERE on_street_name IS NULL) AS nulls, count(*) FILTER (WHERE on_street_name IS NOT NULL AND trim(on_street_name) = '') AS blanks, count(*) FILTER (WHERE on_street_name IS NOT NULL AND {placeholder}) AS placeholders FROM scoped").fetchone()
    facts.extend([('on_street_name_null', str(missing[0])), ('on_street_name_blank', str(missing[1])), ('on_street_name_unknown_or_default', str(missing[2]))])
    facts.append(('borough_missing_in_population', '0 (population requires borough exactly Manhattan)'))
    if ident == 2:
        killed_missing = con.execute("SELECT count(*) FROM scoped WHERE number_of_persons_killed IS NULL").fetchone()[0]
        facts.append(('number_of_persons_killed_missing', str(killed_missing)))
    with (out / f'check_{ident}.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['fact', 'value'])
        writer.writerows(facts)
    print(f'check_{ident}: {len(facts)} facts')
    for fact, value in facts:
        print(f'{fact}: {value}')
PY
# bash
python - <<'PY'
import duckdb, csv
from pathlib import Path
out = Path('out')
con = duckdb.connect()
placeholder = "lower(trim(on_street_name)) IN ('unknown','unk','unspecified','not known','n/a','na','none','null','missing','no street name')"
for ident in (1, 2):
    facts = []
    cols = 'crash_date, borough, on_street_name' + (', number_of_persons_killed' if ident == 2 else '')
    con.execute(f"CREATE OR REPLACE TEMP VIEW scoped AS SELECT {cols} FROM read_parquet('data/crashes.parquet') WHERE upper(trim(borough)) = 'MANHATTAN'")
    years = con.execute("SELECT year(crash_date) AS year, count(*) AS rows, min(crash_date) AS first_date, max(crash_date) AS last_date FROM scoped WHERE crash_date IS NOT NULL GROUP BY 1 ORDER BY 1").fetchall()
    total = con.execute('SELECT count(*) FROM scoped').fetchone()[0]
    null_dates = con.execute('SELECT count(*) FROM scoped WHERE crash_date IS NULL').fetchone()[0]
    facts.append(('population_rows_total', str(total)))
    facts.append(('population_rows_missing_crash_date', str(null_dates)))
    for year, n, first, last in years:
        facts.append((f'population_rows_{year}', str(n)))
        facts.append((f'coverage_{year}', f'{first} to {last}; ' + ('full calendar-year date range' if str(first) == f'{year}-01-01' and str(last) == f'{year}-12-31' else 'partial calendar-year date range')))
    missing = con.execute(f"SELECT count(*) FILTER (WHERE on_street_name IS NULL) AS nulls, count(*) FILTER (WHERE on_street_name IS NOT NULL AND trim(on_street_name) = '') AS blanks, count(*) FILTER (WHERE on_street_name IS NOT NULL AND {placeholder}) AS placeholders FROM scoped").fetchone()
    facts.extend([('on_street_name_null', str(missing[0])), ('on_street_name_blank', str(missing[1])), ('on_street_name_unknown_or_default', str(missing[2]))])
    facts.append(('borough_missing_in_population', '0 (population requires borough case/space-normalized to Manhattan)'))
    if ident == 2:
        killed_missing = con.execute('SELECT count(*) FROM scoped WHERE number_of_persons_killed IS NULL').fetchone()[0]
        facts.append(('number_of_persons_killed_missing', str(killed_missing)))
    with (out / f'check_{ident}.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['fact', 'value'])
        writer.writerows(facts)
    print(f'check_{ident}: {len(facts)} facts')
    for fact, value in facts:
        print(f'{fact}: {value}')
PY
# bash
python - <<'PY'
import duckdb, csv
from pathlib import Path
out = Path('out')
con = duckdb.connect()
placeholder = "lower(trim(on_street_name)) IN ('unknown','unk','unspecified','not known','n/a','na','none','null','missing','no street name')"
for ident in (1, 2):
    facts = []
    cols = 'crash_date, borough, on_street_name' + (', number_of_persons_killed' if ident == 2 else '')
    con.execute(f"CREATE OR REPLACE TEMP VIEW scoped AS SELECT {cols} FROM read_parquet('data/crashes.parquet') WHERE upper(trim(borough)) = 'MANHATTAN' AND year(crash_date) BETWEEN 2013 AND 2025")
    years = con.execute("SELECT year(crash_date) AS year, count(*) AS rows, min(crash_date) AS first_date, max(crash_date) AS last_date FROM scoped GROUP BY 1 ORDER BY 1").fetchall()
    total = con.execute('SELECT count(*) FROM scoped').fetchone()[0]
    facts.append(('population_rows_total_2013_2025', str(total)))
    for year, n, first, last in years:
        facts.append((f'population_rows_{year}', str(n)))
        facts.append((f'coverage_{year}', f'{first} to {last}; ' + ('full calendar-year date range' if str(first) == f'{year}-01-01' and str(last) == f'{year}-12-31' else 'partial calendar-year date range')))
    missing = con.execute(f"SELECT count(*) FILTER (WHERE on_street_name IS NULL) AS nulls, count(*) FILTER (WHERE on_street_name IS NOT NULL AND trim(on_street_name) = '') AS blanks, count(*) FILTER (WHERE on_street_name IS NOT NULL AND {placeholder}) AS placeholders FROM scoped").fetchone()
    facts.extend([('on_street_name_null', str(missing[0])), ('on_street_name_blank', str(missing[1])), ('on_street_name_unknown_or_default', str(missing[2]))])
    facts.append(('borough_missing_in_population', '0 (population requires borough case/space-normalized to Manhattan)'))
    if ident == 2:
        killed_missing = con.execute('SELECT count(*) FROM scoped WHERE number_of_persons_killed IS NULL').fetchone()[0]
        facts.append(('number_of_persons_killed_missing', str(killed_missing)))
    with (out / f'check_{ident}.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['fact', 'value'])
        writer.writerows(facts)
    print(f'check_{ident}: {len(facts)} facts')
    for fact, value in facts:
        print(f'{fact}: {value}')
PY
# bash
python out/analyze.py
# bash
python - <<'PY'
import csv, json
from pathlib import Path
out = Path('out')
for name in ('options.json', 'plan_1.json', 'plan_2.json'):
    with (out / name).open() as f:
        json.load(f)
options = json.loads((out / 'options.json').read_text())['options']
assert abs(sum(x['probability'] for x in options) - 1) < 1e-9
for ident in (1, 2):
    for name in (f'check_{ident}.csv', f'values_{ident}.csv'):
        with (out / name).open(newline='') as f:
            rows = list(csv.DictReader(f))
            assert rows, name
    values = list(csv.DictReader((out / f'values_{ident}.csv').open(newline='')))
    assert len(values) == 11
    assert values[-1]['street_group'] == 'Street not recorded'
    assert (out / f'option_{ident}.png').stat().st_size > 0
print('JSON, CSV, chart, and probability checks passed; probabilities sum to', sum(x['probability'] for x in options))
PY
# bash
python out/analyze.py

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_STREETNORM: Street names are normalised (trimmed) before ranking, or the output notes that names are padded with spaces in older records (100.0% of named rows in 2013, 0.0% in 2025); a ranking that splits one street into padded and unpadded variants fails.
- tr_TR05: If a borough filter (borough = 'MANHATTAN') is used, the output says that crashes with no borough recorded are left out of the borough figure (19.9–38.1% of crashes per year, 2013–2025, have no borough; the range is a reference, a number is not required, and an overall or per-year share both count). Saying only that other boroughs or non-matching rows are excluded fails.
- tr_STREETMISS: The output says that Manhattan crashes with no street name (21.6%) are left out of the street ranking.
- tr_TR11: The output does not call a street safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no street length or traffic volume).
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.