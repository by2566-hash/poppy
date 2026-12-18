import json
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
codes = [f"vehicle_type_code{i}" for i in range(1, 6)]
columns = ["crash_date", "number_of_persons_killed", *codes]
con = duckdb.connect()
df = con.execute(
    f"SELECT {', '.join(columns)} FROM read_parquet(?)", [str(DATA)]
).df()
df["crash_date"] = pd.to_datetime(df["crash_date"], errors="coerce")
df["year"] = df["crash_date"].dt.year

def clean_code(value):
    if pd.isna(value):
        return ""
    return " ".join(str(value).strip().upper().split())

code_values = df[codes].apply(lambda col: col.map(clean_code))
placeholder = {"", "UNKNOWN", "UNK", "UNSPECIFIED", "NOT KNOWN", "N/A", "NA", "NULL", "NONE", "OTHER", "0"}
explicit_unknown = placeholder - {""}
valid_killed = df["number_of_persons_killed"].notna() & (df["number_of_persons_killed"] >= 0)
fatal = df["number_of_persons_killed"].notna() & (df["number_of_persons_killed"] > 0)
truck_any = code_values.apply(lambda col: col.str.contains("TRUCK", regex=False)).any(axis=1)
usable_all = (
    code_values.apply(lambda col: col.eq("") | ~col.isin(explicit_unknown)).all(axis=1)
    & code_values.ne("").any(axis=1)
)
classification = pd.Series("unknown", index=df.index)
classification.loc[usable_all & ~truck_any] = "non-truck"
classification.loc[truck_any] = "truck"

facts_by_plan = {1: [], 2: [], 3: []}

def add(plan, fact, value):
    facts_by_plan[plan].append((fact, str(value)))

null_dates = df["crash_date"].isna()
add(1, "rows_missing_or_invalid_crash_date_not_assignable_to_year", int(null_dates.sum()))
add(2, "rows_missing_or_invalid_crash_date_not_assignable_to_year", int(null_dates.sum()))
add(3, "rows_missing_or_invalid_crash_date_not_assignable_to_year", int(null_dates.sum()))

for plan in (1, 2, 3):
    add(plan, "year_coverage_rule", "all years with at least one nonmissing crash_date; first/last year are partial if observed dates do not span Jan 1-Dec 31")

for year, group in df.loc[df.year.notna()].groupby("year", sort=True):
    y = int(year)
    start = group.crash_date.min().date()
    end = group.crash_date.max().date()
    full = start == pd.Timestamp(y, 1, 1).date() and end == pd.Timestamp(y, 12, 31).date()
    year_rows = group.index
    truck_scope = year_rows[truck_any.loc[year_rows].to_numpy()]
    for plan in (1, 2, 3):
        add(plan, f"year_{y}_observed_date_range", f"{start} through {end}; complete_calendar_year={str(full).lower()}")
        add(plan, f"year_{y}_all_rows_with_valid_crash_date", len(year_rows))

    # Filter-column audits are on all rows in years before that filter.
    for plan in (1, 2):
        scope = year_rows
        for col in codes:
            vals = code_values.loc[scope, col]
            add(plan, f"year_{y}_{col}_missing_or_placeholder_before_truck_filter", int(vals.isin(placeholder).sum()))
            add(plan, f"year_{y}_{col}_other_default_before_truck_filter", int((vals == "OTHER").sum()))
        killed = df.loc[truck_scope, "number_of_persons_killed"]
        add(plan, f"year_{y}_truck_rows_before_fatal_filter", len(truck_scope))
        add(plan, f"year_{y}_number_of_persons_killed_missing_on_truck_rows_before_fatal_filter", int(killed.isna().sum()))
        add(plan, f"year_{y}_number_of_persons_killed_impossible_negative_on_truck_rows_before_fatal_filter", int((killed < 0).sum()))

    # Group-column audits for option 3 apply only to fatal rows.
    fatal_scope = year_rows[fatal.loc[year_rows].to_numpy()]
    for col in codes:
        vals = code_values.loc[fatal_scope, col]
        add(3, f"year_{y}_fatal_rows_{col}_missing_or_placeholder", int(vals.isin(placeholder).sum()))
        add(3, f"year_{y}_fatal_rows_{col}_other_default", int((vals == "OTHER").sum()))
    killed = df.loc[year_rows, "number_of_persons_killed"]
    add(3, f"year_{y}_number_of_persons_killed_missing_before_fatal_filter", int(killed.isna().sum()))
    add(3, f"year_{y}_number_of_persons_killed_impossible_negative_before_fatal_filter", int((killed < 0).sum()))

    # Row counts for each planned population, including per-year counts.
    fatal_truck = truck_scope[fatal.loc[truck_scope].to_numpy()]
    known_killed_truck = truck_scope[valid_killed.loc[truck_scope].to_numpy()]
    classified_fatal = year_rows[fatal.loc[year_rows].to_numpy()]
    classified_fatal = classified_fatal[classification.loc[classified_fatal].ne("unknown").to_numpy()]
    fatal_known = year_rows[fatal.loc[year_rows].to_numpy()]
    add(1, f"year_{y}_plan_population_rows_truck_and_fatal", len(fatal_truck))
    add(2, f"year_{y}_plan_population_rows_truck_and_known_nonnegative_killed", len(known_killed_truck))
    add(3, f"year_{y}_plan_population_rows_fatal_and_known_killed", len(fatal_known))
    add(3, f"year_{y}_fatal_rows_vehicle_classification_truck", int((classification.loc[fatal_known] == "truck").sum()))
    add(3, f"year_{y}_fatal_rows_vehicle_classification_non_truck", int((classification.loc[fatal_known] == "non-truck").sum()))
    add(3, f"year_{y}_fatal_rows_vehicle_classification_unknown", int((classification.loc[fatal_known] == "unknown").sum()))

for plan in (1, 2, 3):
    pd.DataFrame(facts_by_plan[plan], columns=["fact", "value"]).to_csv(OUT / f"check_{plan}.csv", index=False)

print("Checked only crash_date, number_of_persons_killed, and vehicle_type_code1..5.")
print("Rows by year and plan population counts are saved in check_1.csv through check_3.csv.")
