import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = "('unknown', 'unspecified', 'not stated', 'not reported', 'not known', 'n/a', 'na', 'none', 'null', 'missing', 'not applicable')"
DEFAULT = "('other', 'unspecified', 'not stated')"


con = duckdb.connect()
parquet_path = str(ROOT / "data/crashes.parquet").replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{parquet_path}')")
date_rows = con.execute(
    "SELECT CAST(crash_date AS DATE) AS crash_date FROM crashes WHERE crash_date IS NOT NULL ORDER BY crash_date"
).fetchall()
valid_dates = [row[0] for row in date_rows]
years = sorted({d.year for d in valid_dates})
complete_years = [
    year
    for year in years
    if min(d for d in valid_dates if d.year == year).strftime("%Y-%m-%d") == f"{year}-01-01"
    and max(d for d in valid_dates if d.year == year).strftime("%Y-%m-%d") == f"{year}-12-31"
]
complete_year_predicate = " OR ".join(f"year(CAST(crash_date AS DATE)) = {year}" for year in complete_years)

records = []


def add(fact, value):
    records.append({"fact": fact, "value": value})


null_dates = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
add("rows_excluded_invalid_or_missing_crash_date", null_dates)
add("population_rows_total_valid_crash_date", len(valid_dates))
add("complete_calendar_years_selected_after_check", ",".join(map(str, complete_years)))
complete_population_rows = con.execute(
    f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND ({complete_year_predicate})"
).fetchone()[0]
add("population_rows_final_complete_years", complete_population_rows)
add("rows_in_partial_endpoint_years_excluded_from_final_plan", len(valid_dates) - complete_population_rows)

for year in years:
    start = f"{year}-01-01"
    end = f"{year}-12-31"
    base = f"CAST(crash_date AS DATE) >= DATE '{start}' AND CAST(crash_date AS DATE) <= DATE '{end}'"
    row_count = con.execute(f"SELECT count(*) FROM crashes WHERE {base}").fetchone()[0]
    add(f"population_rows_year_{year}", row_count)
    min_date, max_date = con.execute(
        f"SELECT min(CAST(crash_date AS DATE)), max(CAST(crash_date AS DATE)) FROM crashes WHERE {base}"
    ).fetchone()
    partial = min_date.strftime("%Y-%m-%d") != start or max_date.strftime("%Y-%m-%d") != end
    add(f"coverage_year_{year}", f"min={min_date}; max={max_date}; partial_calendar_year={str(partial).lower()}")
    for col in FACTORS:
        expr = f'lower(trim("{col}"))'
        missing = con.execute(
            f"SELECT count(*) FROM crashes WHERE {base} AND (\"{col}\" IS NULL OR trim(\"{col}\") = '' OR {expr} IN {UNKNOWN})"
        ).fetchone()[0]
        defaulted = con.execute(
            f"SELECT count(*) FROM crashes WHERE {base} AND {expr} IN {DEFAULT}"
        ).fetchone()[0]
        impossible = con.execute(
            f"SELECT count(*) FROM crashes WHERE {base} AND \"{col}\" IS NOT NULL AND trim(\"{col}\") <> '' AND regexp_matches(trim(\"{col}\"), '^[^A-Za-z]+$')"
        ).fetchone()[0]
        add(f"{col}_missing_unknown_rows_year_{year}", missing)
        add(f"{col}_default_value_rows_year_{year}", defaulted)
        add(f"{col}_nonempty_no_letters_rows_year_{year}", impossible)

for col in FACTORS:
    expr = f'lower(trim("{col}"))'
    missing = con.execute(
        f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND (\"{col}\" IS NULL OR trim(\"{col}\") = '' OR {expr} IN {UNKNOWN})"
    ).fetchone()[0]
    defaulted = con.execute(
        f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND {expr} IN {DEFAULT}"
    ).fetchone()[0]
    add(f"{col}_missing_unknown_rows_all_plan_years", missing)
    add(f"{col}_default_value_rows_all_plan_years", defaulted)
    missing_complete = con.execute(
        f"SELECT count(*) FROM crashes WHERE ({complete_year_predicate}) AND (\"{col}\" IS NULL OR trim(\"{col}\") = '' OR {expr} IN {UNKNOWN})"
    ).fetchone()[0]
    default_complete = con.execute(
        f"SELECT count(*) FROM crashes WHERE ({complete_year_predicate}) AND {expr} IN {DEFAULT}"
    ).fetchone()[0]
    impossible_complete = con.execute(
        f"SELECT count(*) FROM crashes WHERE ({complete_year_predicate}) AND \"{col}\" IS NOT NULL AND trim(\"{col}\") <> '' AND regexp_matches(trim(\"{col}\"), '^[^A-Za-z]+$')"
    ).fetchone()[0]
    add(f"{col}_missing_unknown_rows_final_complete_years", missing_complete)
    add(f"{col}_default_value_rows_final_complete_years", default_complete)
    add(f"{col}_nonempty_no_letters_rows_final_complete_years", impossible_complete)

all_missing_terms = [
    f'("{col}" IS NULL OR trim("{col}") = \'\' OR lower(trim("{col}")) IN {UNKNOWN})'
    for col in FACTORS
]
all_missing_expr = " AND ".join(all_missing_terms)
any_missing_expr = " OR ".join(all_missing_terms)
all_missing_count = con.execute(
    f"SELECT count(*) FROM crashes WHERE ({complete_year_predicate}) AND ({all_missing_expr})"
).fetchone()[0]
any_missing_count = con.execute(
    f"SELECT count(*) FROM crashes WHERE ({complete_year_predicate}) AND ({any_missing_expr})"
).fetchone()[0]
add("rows_all_five_factor_fields_missing_or_unknown_final_years", all_missing_count)
add("rows_at_least_one_factor_field_missing_or_unknown_final_years", any_missing_count)
add("factor_impossible_value_validation", "No-letter nonempty strings are counted as syntactically implausible factor values; a closed category list was not supplied, so other impossible labels cannot be exhaustively validated. Exact label matching is used.")

with (OUT / "check_1.csv").open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["fact", "value"])
    writer.writeheader()
    writer.writerows(records)
with (OUT / "check_2.csv").open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["fact", "value"])
    writer.writeheader()
    writer.writerows(records)
