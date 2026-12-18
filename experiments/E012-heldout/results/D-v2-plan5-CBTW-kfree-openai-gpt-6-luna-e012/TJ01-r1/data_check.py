import csv
import duckdb

SOURCE = 'data/crashes.parquet'
YEARS = list(range(2013, 2026))


def run_check(option_id, outcome_columns):
    con = duckdb.connect()
    con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{SOURCE}')")
    facts = []

    def add(fact, value):
        facts.append((fact, str(value)))

    coverage = con.execute(
        "SELECT min(crash_date), max(crash_date), count(*) FILTER (WHERE crash_date IS NULL) "
        "FROM crashes"
    ).fetchone()
    add('date coverage: first nonmissing crash_date', coverage[0])
    add('date coverage: last nonmissing crash_date', coverage[1])
    add('crash_date missing across file before year filter', coverage[2])

    year_counts = dict(con.execute(
        "SELECT year(crash_date), count(*) FROM crashes "
        "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' "
        "GROUP BY 1"
    ).fetchall())

    dates = con.execute(
        "SELECT year(crash_date) AS yr, count(*) AS n "
        "FROM crashes WHERE crash_date >= DATE '2013-01-01' "
        "AND crash_date < DATE '2026-01-01' GROUP BY 1"
    ).fetchall()
    counts = dict(dates)
    for year in YEARS:
        add(f'{year}: crash rows in plan years', counts.get(year, 0))
        add(f'{year}: share of included rows with missing/impossible crash_date', '0 (included only when crash_date is a valid date in this year)')

    for year in YEARS:
        if year in counts:
            add(f'{year}: rows grouped into selected calendar-year value {year}', counts[year])

    select_cols = ', '.join(
        f"count(*) FILTER (WHERE {col} IS NULL) AS {col}_nulls" for col in outcome_columns
    )
    annual_nulls = con.execute(
        f"SELECT year(crash_date), {select_cols} FROM crashes "
        "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' "
        "GROUP BY 1 ORDER BY 1"
    ).fetchall()
    null_by_year = {r[0]: r[1:] for r in annual_nulls}
    for col_index, col in enumerate(outcome_columns):
        total_nulls = sum((vals[col_index] if vals else 0) for vals in null_by_year.values())
        add(f'{col}: rows missing (NULL) in plan years; outcome values not tabulated', total_nulls)
        for year in YEARS:
            if year in null_by_year:
                add(f'{year}: {col} rows missing (NULL); outcome values not tabulated', null_by_year[year][col_index])

    add('partial-year assessment', f"max crash_date is {coverage[1]}; {coverage[1].year} is included only through that date" if coverage[1] else 'no nonmissing crash_date')
    with open(f'out/check_{option_id}.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['fact', 'value'])
        writer.writerows(facts)
    con.close()


run_check(1, ['number_of_pedestrians_killed'])
run_check(2, ['number_of_pedestrians_killed', 'number_of_pedestrians_injured'])
