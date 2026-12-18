import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = ["", "UNKNOWN", "UNK", "UNKN", "N/A", "NA", "NONE", "NULL", "NOT REPORTED", "NOT KNOWN", "UNSPECIFIED", "NO DATA", "-", "?"]

con = duckdb.connect()
data_sql_path = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{data_sql_path}')")

rows = con.execute("""
    SELECT EXTRACT(year FROM crash_date)::INTEGER AS year,
           COUNT(*) AS crash_rows,
           MIN(crash_date) AS first_date,
           MAX(crash_date) AS last_date,
           COUNT(*) FILTER (WHERE crash_date IS NULL) AS date_missing,
           COUNT(*) FILTER (WHERE crash_date IN (DATE '1900-01-01', DATE '1970-01-01', DATE '0001-01-01')) AS date_default
    FROM crashes
    GROUP BY 1
    ORDER BY 1
""").fetchall()
years = [row[0] for row in rows if row[0] is not None]
year_set = set(years)
unknown_sql = ", ".join("'" + token.replace("'", "''") + "'" for token in UNKNOWN)

facts = []
def add(fact, value):
    facts.append((fact, str(value)))

add("population_definition", "All crash rows with crash_date in each calendar year represented in the file; outcome counts are intentionally not included in the data check")
add("missing_value_rule", "NULL, blank, and common unknown placeholders (UNKNOWN, UNK, UNKN, N/A, NA, NONE, NULL, NOT REPORTED, NOT KNOWN, UNSPECIFIED, NO DATA, hyphen, question mark); negative person-killed counts are impossible; crash-date defaults checked at 1900-01-01, 1970-01-01, and 0001-01-01")
add("outcome_filter_check_scope", "Person-killed missing/impossible values are checked, but counts of rows selected by the fatal-outcome condition are deferred to analysis to avoid reporting outcome totals in the data-check stage")
add("years_present", ", ".join(map(str, years)))
for year, count, first_date, last_date, missing, default in rows:
    if year is None:
        add("rows_without_year", count)
        continue
    add(f"rows_in_year_{year}", count)
    add(f"date_range_in_year_{year}", f"{first_date} through {last_date}")
    is_partial = first_date.isoformat() != f"{year}-01-01" or last_date.isoformat() != f"{year}-12-31"
    add(f"year_{year}_calendar_completeness", "partial or not fully observed" if is_partial else "full calendar year represented")
    add(f"crash_date_missing_rows_{year}", missing)
    add(f"crash_date_default_rows_{year}", default)

for column in ["number_of_persons_killed", *VEHICLE_COLUMNS]:
    nullish = f"{column} IS NULL OR UPPER(TRIM(CAST({column} AS VARCHAR))) IN ({unknown_sql})"
    if column == "number_of_persons_killed":
        # A negative count is impossible; avoid disclosing any counts of the outcome itself.
        nullish = f"{nullish} OR {column} < 0"
    overall = con.execute(f"SELECT COUNT(*) FILTER (WHERE {nullish}), COUNT(*) FROM crashes").fetchone()
    add(f"{column}_missing_or_impossible_rows_all_years", f"{overall[0]} of {overall[1]}")
    for year in years:
        annual = con.execute(f"""
            SELECT COUNT(*) FILTER (WHERE {nullish}), COUNT(*)
            FROM crashes WHERE EXTRACT(year FROM crash_date) = ?
        """, [year]).fetchone()
        share = annual[0] / annual[1] if annual[1] else 0
        add(f"{column}_missing_share_{year}", f"{share:.6%} ({annual[0]} of {annual[1]} rows)")

for year in years:
    total = con.execute("SELECT COUNT(*) FROM crashes WHERE EXTRACT(year FROM crash_date) = ?", [year]).fetchone()[0]
    truck_predicates = [f"UPPER(TRIM(COALESCE({col}, ''))) LIKE '%TRUCK%'" for col in VEHICLE_COLUMNS]
    truck_expr = " OR ".join(truck_predicates)
    any_known_expr = " OR ".join([f"(NULLIF(TRIM(COALESCE({col}, '')), '') IS NOT NULL AND UPPER(TRIM({col})) NOT IN (" + unknown_sql + "))" for col in VEHICLE_COLUMNS])
    hits, no_hit, no_usable = con.execute(f"""
        SELECT COUNT(*) FILTER (WHERE {truck_expr}),
               COUNT(*) FILTER (WHERE NOT ({truck_expr})),
               COUNT(*) FILTER (WHERE NOT ({any_known_expr}))
        FROM crashes WHERE EXTRACT(year FROM crash_date) = ?
    """, [year]).fetchone()
    share = hits / total if total else 0
    add(f"truck_code_classification_rows_{year}", f"TRUCK substring present: {hits} ({share:.6%} of year rows); no TRUCK substring: {no_hit}; all five vehicle type fields missing/unknown: {no_usable}")
    for column in VEHICLE_COLUMNS:
        count = con.execute(f"""
            SELECT COUNT(*) FROM crashes
            WHERE EXTRACT(year FROM crash_date) = ?
              AND UPPER(TRIM(COALESCE({column}, ''))) LIKE '%TRUCK%'
        """, [year]).fetchone()[0]
        add(f"{column}_TRUCK_substring_rows_{year}", count)

# Record the check per plan; both use the same source years and vehicle-code definition.
for plan_id in (1, 2):
    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
