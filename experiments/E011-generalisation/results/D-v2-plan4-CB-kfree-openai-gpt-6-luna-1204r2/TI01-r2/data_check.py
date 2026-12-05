import csv
import duckdb

PARQUET = "./data/crashes.parquet"
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
OUTCOME_COLUMNS = ["number_of_persons_injured", "number_of_persons_killed"]
YEARS = range(2013, 2026)
UNKNOWN = [
    "UNKNOWN", "UNK", "UNSPECIFIED", "UNABLE TO DETERMINE", "N/A", "NA",
    "NONE", "NULL", "0", "-"
]

conn = duckdb.connect()
select_cols = ", ".join(["crash_date", *OUTCOME_COLUMNS, *TYPE_COLUMNS])
normalized = {
    c: f"upper(trim(coalesce(cast({c} as varchar), '')))" for c in TYPE_COLUMNS
}
taxi_match = " OR ".join(f"{normalized[c]} = 'TAXI'" for c in TYPE_COLUMNS)
private_labels = [
    "PASSENGER VEHICLE", "SEDAN", "4 DR SEDAN", "2 DR SEDAN",
    "SPORT UTILITY / STATION WAGON"
]
private_match = " OR ".join(
    f"{normalized[c]} IN ({', '.join(repr(v) for v in private_labels)})"
    for c in TYPE_COLUMNS
)
query = f"""
WITH y AS (
  SELECT {select_cols}
  FROM read_parquet('{PARQUET}')
  WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
),
classified AS (
  SELECT *, ({taxi_match}) AS has_taxi, ({private_match}) AS has_private
  FROM y
)
SELECT * FROM classified
"""
rows = conn.execute(query).fetchdf()
facts = []

def add(fact, value):
    facts.append({"fact": fact, "value": value})

add("requested_years", "2013-2025 inclusive")
missing_dates = conn.execute(
    f"SELECT count(*) FROM read_parquet('{PARQUET}') WHERE crash_date IS NULL"
).fetchone()[0]
add("crash_date_missing_rows_filewide_unassignable_to_requested_years", missing_dates)
for year in YEARS:
    year_rows = rows[rows.crash_date.dt.year == year]
    if year_rows.empty:
        add(f"all_crash_rows_{year}", 0)
        add(f"date_coverage_{year}", "no rows")
    else:
        add(f"all_crash_rows_{year}", len(year_rows))
        add(
            f"date_coverage_{year}",
            f"{year_rows.crash_date.min().date()} through {year_rows.crash_date.max().date()}"
        )
    for group in ("taxi", "private_car"):
        group_rows = year_rows[
            ((year_rows.has_taxi) if group == "taxi" else (year_rows.has_private))
        ]
        complete = group_rows[OUTCOME_COLUMNS].notna().all(axis=1)
        add(f"{group}_population_rows_{year}_before_outcome_filter", len(group_rows))
        add(f"{group}_population_rows_{year}_with_complete_outcomes", int(complete.sum()))
        add(f"{group}_population_rows_{year}_dropped_for_missing_outcome", int((~complete).sum()))

all_rows = rows
for column in TYPE_COLUMNS:
    val = all_rows[column].fillna("").str.strip().str.upper()
    missing = val.eq("") | val.isin(UNKNOWN)
    defaults = val.isin(["0", "-", "UNKNOWN", "UNSPECIFIED"])
    add(f"{column}_missing_or_unknown_in_all_requested_years_before_vehicle_filter", int(missing.sum()))
    add(f"{column}_default_or_unknown_values_in_all_requested_years_before_vehicle_filter", int(defaults.sum()))
    for group in ("taxi", "private_car"):
        selected = all_rows[all_rows.has_taxi] if group == "taxi" else all_rows[all_rows.has_private]
        val_group = selected[column].fillna("").str.strip().str.upper()
        missing_group = val_group.eq("") | val_group.isin(UNKNOWN)
        add(f"{column}_missing_or_unknown_within_{group}_population", int(missing_group.sum()))

for group in ("taxi", "private_car"):
    selected = all_rows[all_rows.has_taxi] if group == "taxi" else all_rows[all_rows.has_private]
    for column in OUTCOME_COLUMNS:
        add(f"{column}_missing_within_{group}_population", int(selected[column].isna().sum()))
    complete_all = selected[OUTCOME_COLUMNS].notna().all(axis=1)
    add(f"{group}_population_rows_dropped_for_missing_either_outcome", int((~complete_all).sum()))
    add(f"{group}_population_rows_all_requested_years", len(selected))

overlap = all_rows[all_rows.has_taxi & all_rows.has_private]
add("crashes_classified_as_both_groups_all_requested_years", len(overlap))
for year in YEARS:
    add(
        f"crashes_classified_as_both_groups_{year}",
        int((overlap.crash_date.dt.year == year).sum())
    )

with open("./out/check_1.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["fact", "value"])
    writer.writeheader()
    writer.writerows(facts)
with open("./out/check_2.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["fact", "value"])
    writer.writeheader()
    writer.writerows(facts)
