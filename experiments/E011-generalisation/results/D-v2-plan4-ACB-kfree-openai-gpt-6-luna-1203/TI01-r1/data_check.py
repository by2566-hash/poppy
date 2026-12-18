import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
PARQUET = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
YEARS = range(2013, 2026)
PLACEHOLDERS = {"", "0", "?", "unknown", "unknown vehicle", "unk", "unspecified", "not specified", "not known", "not reported", "not provided", "not available", "unavailable", "unreported", "missing", "not applicable", "n/a", "na", "n.a.", "null", "none", "nil", "-"}

columns = ", ".join(["crash_date", *TYPE_COLS, "number_of_persons_injured"])
rows = duckdb.connect().execute(
    f"SELECT {columns} FROM read_parquet(?) "
    "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'",
    [str(PARQUET)],
).fetchdf()
rows["year"] = rows["crash_date"].dt.year

def normalized(series):
    return series.astype("string").str.strip().str.casefold()

def memberships(df):
    vals = [normalized(df[col]) for col in TYPE_COLS]
    taxi = False
    sedan = False
    for values in vals:
        taxi = taxi | values.eq("taxi").fillna(False)
        sedan = sedan | values.eq("sedan").fillna(False)
    return {"Taxi": taxi, "Sedan": sedan}

groups = memberships(rows)

for plan_id in (1, 2):
    facts = []

    def add(fact, value):
        facts.append((fact, str(value)))

    add("all_crashes_in_plan_years", len(rows))
    for year in YEARS:
        year_rows = rows[rows["year"] == year]
        add(f"all_crashes_{year}", len(year_rows))
        if len(year_rows):
            first = year_rows["crash_date"].min().date().isoformat()
            last = year_rows["crash_date"].max().date().isoformat()
            add(f"coverage_{year}", f"{first} to {last}; partial={first != f'{year}-01-01' or last != f'{year}-12-31'}")
        else:
            add(f"coverage_{year}", "no rows; year not covered")

    for col in TYPE_COLS:
        values = normalized(rows[col])
        add(f"{col}_missing_or_placeholder_all_year_rows", int(values.isna().sum() + values.isin(PLACEHOLDERS).sum()))
        # Report repeated default-like placeholders separately, without inspecting outcomes.
        add(f"{col}_unspecified_default_all_year_rows", int(values.eq("unspecified").sum()))

    for group, mask in groups.items():
        group_rows = rows[mask]
        add(f"{group}_involved_crash_rows_total", len(group_rows))
        add(f"{group}_involved_crash_rows_with_missing_persons_injured", int(group_rows["number_of_persons_injured"].isna().sum()))
        add(f"{group}_involved_rows_retained_for_metric", int(group_rows["number_of_persons_injured"].notna().sum()))
        for year in YEARS:
            group_year = group_rows[group_rows["year"] == year]
            add(f"{group}_involved_rows_{year}", len(group_year))
            add(f"{group}_retained_rows_{year}", int(group_year["number_of_persons_injured"].notna().sum()))

    add("rows_in_both_taxi_and_sedan_groups", int((groups["Taxi"] & groups["Sedan"]).sum()))
    add("rows_in_neither_taxi_nor_sedan_group", int((~groups["Taxi"] & ~groups["Sedan"]).sum()))
    add("grouping_definition_missing_rows", 0)
    add("type_code_validation_note", "Only exact normalized Taxi and Sedan codes are assigned; no complete allowed-code dictionary is supplied, so other non-placeholder labels are not called impossible.")
    add("outcome_value_validation_note", "Only missingness was checked for number_of_persons_injured; values were not tallied or summed in this check.")

    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
