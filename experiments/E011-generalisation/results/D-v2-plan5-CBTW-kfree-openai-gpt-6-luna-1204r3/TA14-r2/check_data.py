import csv
import json
from collections import Counter

import duckdb
import pandas as pd


DATA = "data/crashes.parquet"
VEHICLE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
DEATH_COL = "number_of_persons_killed"

con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{DATA}')")

# Establish the file's year coverage first; a complete year must contain both
# Jan 1 and Dec 31 in the observed date range.
coverage = con.execute(
    """SELECT year(crash_date) AS yr, count(*) AS rows,
              min(crash_date) AS first_date, max(crash_date) AS last_date
       FROM crashes WHERE crash_date IS NOT NULL GROUP BY yr ORDER BY yr"""
).fetchdf()
crash_date_missing_rows = int(
    con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
)
complete_years = [
    int(r.yr) for r in coverage.itertuples()
    if str(r.first_date)[:10] == f"{int(r.yr):04d}-01-01"
    and str(r.last_date)[:10] == f"{int(r.yr):04d}-12-31"
]
years_sql = ",".join(map(str, complete_years)) or "NULL"

# Only inspect the planned dates, row counts, vehicle-code columns used to
# define truck involvement, and missingness of the death field. No death
# values, outcomes, totals, rates, or shares are computed in this check.
base_rows = con.execute(
    f"""SELECT year(crash_date) AS yr, {', '.join(VEHICLE_COLS)},
              {DEATH_COL}
       FROM crashes WHERE year(crash_date) IN ({years_sql})"""
).fetchdf()

unknown_tokens = {
    "UNKNOWN", "UNKN", "UNK", "UNSPECIFIED", "N/A", "NA", "NONE", "NULL",
    "NOT REPORTED", "NOT KNOWN", "NOT PROVIDED", "NOT AVAILABLE", "NO DATA",
    "NO INFO", "OTHER/UNKNOWN", "-", "--", "?", "0"
}
def missing_token(value):
    if pd.isna(value):
        return True
    text = str(value).strip()
    return not text or text.upper() in unknown_tokens

truck_match = lambda value: (not missing_token(value)) and "TRUCK" in str(value).upper()
facts = {1: [], 2: [], 3: []}
def add(plan, name, value):
    facts[plan].append((name, value))

for row in coverage.itertuples():
    yr = int(row.yr)
    partial = yr not in complete_years
    for plan in facts:
        add(plan, f"coverage.year.{yr}", json.dumps({
            "rows_all_dates": int(row.rows), "first_date": str(row.first_date)[:10],
            "last_date": str(row.last_date)[:10], "partial_year": partial
        }))

for plan in facts:
    add(plan, "plan.years_used", json.dumps(complete_years))
    add(plan, "crash_date.missing_rows_without_assignable_year", str(crash_date_missing_rows))

plan_truck_rows = 0
plan_missing_death_rows = 0
for yr in complete_years:
    year_rows = base_rows[base_rows["yr"] == yr]
    truck_any = year_rows[VEHICLE_COLS].apply(
        lambda col: col.map(truck_match)
    ).any(axis=1)
    n = len(year_rows)
    n_truck_rows = int(truck_any.sum())
    n_missing_deaths_in_trucks = int(year_rows.loc[truck_any, DEATH_COL].isna().sum())
    plan_truck_rows += n_truck_rows
    plan_missing_death_rows += n_missing_deaths_in_trucks
    for plan in facts:
        add(plan, f"rows.year.{yr}", json.dumps({
            "all_crash_rows_in_plan_year": n,
            "truck_coded_crash_rows_before_death_filter": n_truck_rows,
            "truck_rows_missing_number_of_persons_killed": n_missing_deaths_in_trucks
        }))
        add(plan, f"death_column_missing.year.{yr}", json.dumps({
            "column": DEATH_COL,
            "missing_truck_rows": n_missing_deaths_in_trucks,
            "truck_rows_checked": n_truck_rows,
            "missing_share": (n_missing_deaths_in_trucks / n_truck_rows if n_truck_rows else None)
        }))

    for col in VEHICLE_COLS:
        values = year_rows[col]
        missing_n = int(values.map(missing_token).sum())
        missing_forms = Counter(
            "NULL" if pd.isna(v) else ("EMPTY" if not str(v).strip() else str(v).strip())
            for v in values if missing_token(v)
        )
        selected = Counter(str(v).strip() for v in values if truck_match(v))
        # Include every selected value and its count, including per-year zeros.
        selected_facts = {value: int(count) for value, count in sorted(selected.items())}
        for plan in facts:
            add(plan, f"vehicle_column.{col}.missing_share.year.{yr}", json.dumps({
                "missing_rows_before_truck_filter": missing_n,
                "rows_checked": n,
                "missing_share": missing_n / n if n else None
            }))
            add(plan, f"vehicle_column.{col}.missing_forms.year.{yr}", json.dumps(dict(missing_forms), sort_keys=True))
            add(plan, f"vehicle_column.{col}.truck_selected_values.year.{yr}", json.dumps(selected_facts, sort_keys=True))

for plan in facts:
    add(plan, "rows.total", json.dumps({
        "all_crash_rows_in_plan_years": int(len(base_rows)),
        "truck_coded_crash_rows_before_death_filter": plan_truck_rows,
        "truck_rows_missing_number_of_persons_killed": plan_missing_death_rows
    }))

for plan in facts:
    with open(f"out/check_{plan}.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts[plan])

print(json.dumps({"complete_years": complete_years, "coverage": [
    {"year": int(r.yr), "rows": int(r.rows), "first_date": str(r.first_date)[:10],
     "last_date": str(r.last_date)[:10], "partial": int(r.yr) not in complete_years}
    for r in coverage.itertuples()
]}, indent=2))
