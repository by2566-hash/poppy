import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = {
    "", "unknown", "unspecified", "not reported", "not known", "n/a", "na",
    "none", "null", "not applicable", "missing", "undetermined",
}
YEARS = list(range(2013, 2026))

con = duckdb.connect()
data_literal = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{data_literal}')")
year_list = ",".join(str(y) for y in YEARS)
coverage = con.execute(
    f"SELECT min(crash_date), max(crash_date), count(*) FILTER (WHERE crash_date IS NULL) "
    f"FROM crashes WHERE year(crash_date) IN ({year_list})"
).fetchone()
facts = []


def add(fact, value):
    facts.append({"fact": fact, "value": str(value)})


add("planned_years", f"{YEARS[0]}-{YEARS[-1]}")
add("planned_year_date_bounds", f"{coverage[0]} to {coverage[1]}")
add("crash_date_missing_rows_in_planned_years", coverage[2])
file_coverage = con.execute(
    "SELECT min(crash_date), max(crash_date), count(*) FILTER (WHERE crash_date IS NULL) FROM crashes"
).fetchone()
add("file_date_bounds", f"{file_coverage[0]} to {file_coverage[1]}")
add("crash_date_missing_rows_in_file", file_coverage[2])
year_counts = con.execute(
    f"SELECT year(crash_date)::INTEGER AS yr, count(*) AS rows FROM crashes "
    f"WHERE year(crash_date) IN ({year_list}) GROUP BY yr ORDER BY yr"
).fetchall()
for yr, n in year_counts:
    add(f"rows_year_{yr}", n)

for yr in YEARS:
    start, end, n = con.execute(
        "SELECT min(crash_date), max(crash_date), count(*) FROM crashes "
        "WHERE year(crash_date) = ?", [yr]
    ).fetchone()
    complete = start == pd.Timestamp(yr, 1, 1).date() and end == pd.Timestamp(yr, 12, 31).date()
    add(f"year_{yr}_date_bounds", f"{start} to {end}; rows={n}")
    add(f"year_{yr}_appears_partial_by_observed_date_bounds", not complete)

add("partial_file_years_excluded", "2012 (2012-07-01 to 2012-12-31) and 2026 (2026-01-01 to 2026-06-11); outside final plan")
for excluded_year in (2012, 2026):
    excluded_rows = con.execute(
        "SELECT count(*) FROM crashes WHERE year(crash_date) = ?", [excluded_year]
    ).fetchone()[0]
    add(f"excluded_partial_year_{excluded_year}_rows", excluded_rows)
row_changes = [(abs(year_counts[i][1] - year_counts[i - 1][1]), year_counts[i - 1][0], year_counts[i][0], year_counts[i - 1][1], year_counts[i][1]) for i in range(1, len(year_counts))]
largest = max(row_changes)
add("largest_neighboring_year_row_count_change", f"{largest[1]} to {largest[2]}: {largest[0]} rows ({largest[3]} to {largest[4]})")

for col in FACTORS:
    quoted = '"' + col + '"'
    expression = f"lower(trim(cast({quoted} AS VARCHAR)))"
    missing = f"({quoted} IS NULL OR {expression} IN ({','.join(repr(v) for v in sorted(UNKNOWN))}))"
    total, unspecified = con.execute(
        f"SELECT count(*) FILTER (WHERE {missing}), count(*) FILTER (WHERE {expression} = 'unspecified') "
        f"FROM crashes WHERE year(crash_date) IN ({year_list})"
    ).fetchone()
    add(f"{col}_missing_or_unknown_rows_planned_years", total)
    add(f"{col}_Unspecified_default_rows_planned_years", unspecified)
    for yr in YEARS:
        n, miss, alcohol = con.execute(
            f"SELECT count(*), count(*) FILTER (WHERE {missing}), "
            f"count(*) FILTER (WHERE trim(cast({quoted} AS VARCHAR)) = 'Alcohol Involvement') "
            f"FROM crashes WHERE year(crash_date) = ?", [yr]
        ).fetchone()
        add(f"{col}_year_{yr}_missing_or_unknown_rows", miss)
        add(f"{col}_year_{yr}_missing_or_unknown_share", round(miss / n, 8) if n else None)
        add(f"{col}_year_{yr}_Alcohol_Involvement_rows", alcohol)

pd.DataFrame(facts, columns=["fact", "value"]).to_csv(OUT / "check_1.csv", index=False)
pd.DataFrame(facts, columns=["fact", "value"]).to_csv(OUT / "check_2.csv", index=False)
print(json.dumps({"coverage": coverage, "years": YEARS, "rows_by_year": year_counts}, default=str))
