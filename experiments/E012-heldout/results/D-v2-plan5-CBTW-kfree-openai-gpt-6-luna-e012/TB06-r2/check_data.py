import csv
import sys

import duckdb
import pandas as pd


plan_id = int(sys.argv[1])
group_col = {1: "borough", 2: "zip_code", 3: "borough"}[plan_id]
parquet = "data/crashes.parquet"
con = duckdb.connect()
df = con.execute(
    f"SELECT crash_date, {group_col} FROM read_parquet(?)", [parquet]
).df()
df["crash_date"] = pd.to_datetime(df["crash_date"], errors="coerce")
df["year"] = df["crash_date"].dt.year
df["raw_group"] = df[group_col].astype("string")

unknown_tokens = {
    "", "unknown", "unk", "unspecified", "not specified", "n/a", "na",
    "none", "null", "nan", "missing", "-", "0", "00000", "99999",
}
boroughs = {"bronx", "brooklyn", "manhattan", "queens", "staten island"}


def classify(value):
    if pd.isna(value) or value.strip().lower() in unknown_tokens:
        return "Missing/unknown"
    if group_col == "borough":
        if value.strip().lower() not in boroughs:
            return "Unrecognized borough"
        return value.strip()
    cleaned = value.strip()
    if not (len(cleaned) == 5 and cleaned.isdigit() and cleaned != "00000"):
        return "Invalid ZIP code"
    return cleaned


df["group"] = df["raw_group"].map(classify)
valid_dates = df[df["year"].notna()].copy()
years = sorted(valid_dates["year"].astype(int).unique().tolist())
usable_groups = {"BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND"} if group_col == "borough" else None
if group_col == "borough":
    valid_dates["usable_location"] = valid_dates["group"].str.upper().isin(usable_groups)
else:
    valid_dates["usable_location"] = ~valid_dates["group"].isin(["Missing/unknown", "Invalid ZIP code"])
facts = []


def add(fact, value):
    facts.append((fact, str(value)))


add("plan_id", plan_id)
add("group_column", group_col)
add("rows_with_missing_crash_date_excluded_from_years", int(df["year"].isna().sum()))
add("rows_in_all_plan_years", len(valid_dates))
add("rows_in_final_population_all_years_before_full_year_filter", int(valid_dates["usable_location"].sum()))
add("number_of_calendar_years", len(years))
if years:
    add("first_year", years[0])
    add("last_year", years[-1])
    for year in years:
        rows = valid_dates[valid_dates["year"].astype(int) == year]
        add(f"rows_in_year_{year}", len(rows))
        add(f"final_population_rows_in_year_{year}", int(rows["usable_location"].sum()))
    for label, year in (("first", years[0]), ("last", years[-1])):
        rows = valid_dates[valid_dates["year"].astype(int) == year]
        first_day = rows["crash_date"].min().date().isoformat()
        last_day = rows["crash_date"].max().date().isoformat()
        add(f"{label}_year_{year}_observed_date_range", f"{first_day} through {last_day}")
        add(f"{label}_year_{year}_is_partial", first_day != f"{year}-01-01" or last_day != f"{year}-12-31")

    all_values = sorted(valid_dates["group"].unique().tolist())
    for year in years:
        rows = valid_dates[valid_dates["year"].astype(int) == year]
        missing_n = int(rows["group"].isin(["Missing/unknown", "Unrecognized borough", "Invalid ZIP code"]).sum())
        add(f"year_{year}_rows", len(rows))
        add(f"year_{year}_{group_col}_missing_invalid_or_default_rows", missing_n)
        add(f"year_{year}_{group_col}_missing_invalid_or_default_share", f"{missing_n / len(rows):.8f}" if len(rows) else "NA")
        add(f"year_{year}_final_population_rows", int(rows["usable_location"].sum()))
        for value in all_values:
            n = int((rows["group"] == value).sum())
            if n:
                add(f"year_{year}_{group_col}_group_count:{value}", n)

    n = int(valid_dates["group"].isin(["Missing/unknown", "Unrecognized borough", "Invalid ZIP code"]).sum())
    add(f"all_years_{group_col}_missing_invalid_or_default_rows", n)
    add(f"all_years_{group_col}_missing_invalid_or_default_share", f"{n / len(valid_dates):.8f}" if len(valid_dates) else "NA")

with open(f"out/check_{plan_id}.csv", "w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)
