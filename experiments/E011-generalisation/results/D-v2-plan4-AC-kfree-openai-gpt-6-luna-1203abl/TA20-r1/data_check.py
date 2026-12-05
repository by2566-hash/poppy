import csv
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
PARQUET = str(ROOT / "data" / "crashes.parquet")
OUT = Path(__file__).resolve().parent
PLACEHOLDERS = "('', 'unknown', 'unspecified', 'not known', 'not reported', 'n/a', 'na', 'none', 'null', '0')"
FINAL_YEARS = list(range(2013, 2026))

con = duckdb.connect()
years = con.execute(
    f"SELECT DISTINCT year(crash_date) AS y FROM read_parquet('{PARQUET}') ORDER BY y"
).fetchall()
all_years = [int(row[0]) for row in years]

facts = {1: [], 2: [], 3: []}
for option in (1, 2, 3):
    outcome_column = None
    if option in (2, 3):
        outcome_column = "number_of_persons_injured" if option == 2 else "number_of_persons_killed"
    outcome_select = f", {outcome_column}" if outcome_column else ""
    base = f"""
        SELECT year(crash_date) AS y, crash_date, borough, on_street_name{outcome_select}
        FROM read_parquet('{PARQUET}')
    """
    facts[option].append(("candidate_years", ",".join(map(str, all_years))))
    facts[option].append(("final_candidate_years_after_calendar_coverage_check", ",".join(map(str, FINAL_YEARS))))
    for y in all_years:
        row = con.execute(
            f"""SELECT count(*) AS rows,
                count(*) FILTER (WHERE upper(trim(coalesce(borough, ''))) = 'MANHATTAN') AS manhattan_rows,
                min(crash_date), max(crash_date)
                FROM ({base}) WHERE y = {y}"""
        ).fetchone()
        facts[option].extend([
            (f"rows_year_{y}", row[0]),
            (f"manhattan_rows_year_{y}", row[1]),
            (f"date_range_year_{y}", f"{row[2]} through {row[3]}"),
            (f"partial_calendar_year_{y}", "yes" if str(row[2]) != f"{y}-01-01" or str(row[3]) != f"{y}-12-31" else "no"),
        ])
    borough = con.execute(
        f"""SELECT
            count(*) FILTER (WHERE borough IS NULL OR lower(trim(borough)) IN {PLACEHOLDERS}
                OR upper(trim(borough)) NOT IN ('BRONX','BROOKLYN','MANHATTAN','QUEENS','STATEN ISLAND')),
            count(*) FILTER (WHERE borough IS NULL OR trim(borough) = ''),
            count(*) FILTER (WHERE lower(trim(coalesce(borough, ''))) IN ('unknown','unspecified','not known','not reported','n/a','na','none','null','0'))
            FROM ({base}) WHERE y BETWEEN 2013 AND 2025"""
    ).fetchone()
    facts[option].extend([
        ("borough_missing_or_invalid_rows_before_filter", borough[0]),
        ("borough_null_or_empty_rows_before_filter", borough[1]),
        ("borough_unknown_or_default_token_rows_before_filter", borough[2]),
    ])
    manhattan = f"({base}) WHERE y BETWEEN 2013 AND 2025 AND upper(trim(coalesce(borough, ''))) = 'MANHATTAN'"
    streets = con.execute(
        f"""SELECT count(*) AS total,
            count(*) FILTER (WHERE on_street_name IS NULL OR lower(trim(on_street_name)) IN {PLACEHOLDERS}) AS missing_or_default,
            count(*) FILTER (WHERE on_street_name IS NULL OR trim(on_street_name) = '') AS null_or_empty,
            count(*) FILTER (WHERE lower(trim(coalesce(on_street_name, ''))) IN ('unknown','unspecified','not known','not reported','n/a','na','none','null','0')) AS unknown_or_default
            FROM {manhattan}"""
    ).fetchone()
    facts[option].extend([
        ("manhattan_rows_before_street_filter", streets[0]),
        ("on_street_name_missing_or_default_rows_in_manhattan", streets[1]),
        ("on_street_name_null_or_empty_rows_in_manhattan", streets[2]),
        ("on_street_name_unknown_or_default_token_rows_in_manhattan", streets[3]),
    ])
    street_valid = "on_street_name IS NOT NULL AND lower(trim(on_street_name)) NOT IN " + PLACEHOLDERS
    outcome_valid = f" AND {outcome_column} IS NOT NULL" if outcome_column else ""
    population_total = 0
    for y in FINAL_YEARS:
        year_count = con.execute(
            f"""SELECT count(*) FROM ({base})
                WHERE y = {y}
                  AND upper(trim(coalesce(borough, ''))) = 'MANHATTAN'
                  AND {street_valid}{outcome_valid}"""
        ).fetchone()[0]
        population_total += year_count
        facts[option].append((f"plan_population_rows_year_{y}", year_count))
    facts[option].append(("plan_population_rows_total", population_total))
    if option in (2, 3):
        missing_count = con.execute(
            f"""SELECT count(*) FILTER (WHERE {outcome_column} IS NULL)
                FROM ({base})
                WHERE y BETWEEN 2013 AND 2025
                  AND upper(trim(coalesce(borough, ''))) = 'MANHATTAN'
                  AND on_street_name IS NOT NULL
                  AND lower(trim(on_street_name)) NOT IN {PLACEHOLDERS}"""
        ).fetchone()[0]
        facts[option].append((f"{outcome_column}_missing_rows_in_manhattan_with_usable_street", missing_count))

    with (OUT / f"check_{option}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts[option])
