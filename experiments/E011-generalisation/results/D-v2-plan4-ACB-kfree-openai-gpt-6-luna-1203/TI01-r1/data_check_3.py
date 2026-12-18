import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
YEARS = range(2013, 2026)
PLACEHOLDERS = {"", "0", "?", "unknown", "unknown vehicle", "unk", "unspecified", "not specified", "not known", "not reported", "not provided", "not available", "unavailable", "unreported", "missing", "not applicable", "n/a", "na", "n.a.", "null", "none", "nil", "-"}
columns = ", ".join(["crash_date", *TYPE_COLS, "number_of_persons_killed"])
rows = duckdb.connect().execute(
    f"SELECT {columns} FROM read_parquet(?) "
    "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'",
    [str(ROOT / "data" / "crashes.parquet")],
).fetchdf()
rows["year"] = rows["crash_date"].dt.year

def normalized(series):
    return series.astype("string").str.strip().str.casefold()

taxi = False
sedan = False
for col in TYPE_COLS:
    values = normalized(rows[col])
    taxi = taxi | values.eq("taxi").fillna(False)
    sedan = sedan | values.eq("sedan").fillna(False)
groups = {"Taxi": taxi, "Sedan": sedan}
facts = []

def add(fact, value):
    facts.append((fact, str(value)))

add("all_crashes_in_plan_years", len(rows))
for year in YEARS:
    yr = rows[rows["year"] == year]
    add(f"all_crashes_{year}", len(yr))
    if len(yr):
        first, last = yr["crash_date"].min().date().isoformat(), yr["crash_date"].max().date().isoformat()
        add(f"coverage_{year}", f"{first} to {last}; partial={first != f'{year}-01-01' or last != f'{year}-12-31'}")
    else:
        add(f"coverage_{year}", "no rows; year not covered")

for col in TYPE_COLS:
    values = normalized(rows[col])
    add(f"{col}_missing_or_placeholder_all_year_rows", int(values.isna().sum() + values.isin(PLACEHOLDERS).sum()))
    add(f"{col}_unspecified_default_all_year_rows", int(values.eq("unspecified").sum()))

for group, mask in groups.items():
    cohort = rows[mask]
    add(f"{group}_involved_crash_rows_total", len(cohort))
    add(f"{group}_involved_crash_rows_with_missing_persons_killed", int(cohort["number_of_persons_killed"].isna().sum()))
    add(f"{group}_involved_rows_retained_for_metric", int(cohort["number_of_persons_killed"].notna().sum()))
    for year in YEARS:
        yr = cohort[cohort["year"] == year]
        add(f"{group}_involved_rows_{year}", len(yr))
        add(f"{group}_retained_rows_{year}", int(yr["number_of_persons_killed"].notna().sum()))

add("rows_in_both_taxi_and_sedan_groups", int((taxi & sedan).sum()))
add("rows_in_neither_taxi_nor_sedan_group", int((~taxi & ~sedan).sum()))
add("grouping_definition_missing_rows", 0)
add("type_code_validation_note", "Only exact normalized Taxi and Sedan codes are assigned; no complete allowed-code dictionary is supplied, so other non-placeholder labels are not called impossible.")
add("outcome_value_validation_note", "Only missingness was checked for number_of_persons_killed; values were not tallied or summed in this check.")

with (OUT / "check_3.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)
