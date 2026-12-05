import sys
from pathlib import Path

import duckdb
import pandas as pd


root = Path(__file__).resolve().parents[1]
out = root / "out"
plan_id = int(sys.argv[1])
outcome_columns = {
    1: ["number_of_persons_injured", "number_of_persons_killed"],
    2: ["number_of_persons_killed"],
    3: ["number_of_persons_injured", "number_of_persons_killed"],
}[plan_id]
type_columns = [f"vehicle_type_code{i}" for i in range(1, 6)]
columns = ["crash_date", *type_columns, *outcome_columns]
parquet = (root / "data" / "crashes.parquet").as_posix().replace("'", "''")
selected = ", ".join(f'"{name}"' for name in columns)
df = duckdb.connect().execute(
    f"SELECT {selected} FROM read_parquet('{parquet}')"
).fetchdf()
df["crash_date"] = pd.to_datetime(df["crash_date"], errors="coerce")
df["year"] = df["crash_date"].dt.year

def type_text(value):
    if pd.isna(value):
        return ""
    return str(value).strip().upper()


unknown_defaults = {
    "", "UNKNOWN", "UNKN", "UNSPECIFIED", "NOT SPECIFIED", "NOT REPORTED",
    "NOT AVAILABLE", "N/A", "NA", "NONE", "NULL", "OTHER", "0",
}
missing_type = {}
for column in type_columns:
    texts = df[column].map(type_text)
    missing_type[column] = texts.isin(unknown_defaults)

normalized = pd.DataFrame(missing_type)
nonmissing_text = pd.DataFrame({column: df[column].map(type_text) for column in type_columns})
suv_flags = nonmissing_text.apply(
    lambda col: col.str.contains(r"SUV|SPORT\s+UTILITY", regex=True, na=False)
)
car_flags = nonmissing_text.apply(
    lambda col: col.str.contains(r"SEDAN|PASSENGER\s+(?:CAR|VEHICLE)", regex=True, na=False)
)
has_suv = suv_flags.any(axis=1)
has_car = car_flags.any(axis=1)
population = has_suv | has_car

records = []

def fact(name, value):
    records.append({"fact": name, "value": str(value)})


valid_year_rows = df["year"].notna()
fact("crash_date_missing_rows_in_file", int((~valid_year_rows).sum()))
for year in sorted(df.loc[valid_year_rows, "year"].unique().astype(int)):
    year_mask = df["year"].eq(year)
    year_dates = df.loc[year_mask, "crash_date"]
    first = year_dates.min().date().isoformat()
    last = year_dates.max().date().isoformat()
    full_calendar_year_by_endpoints = first == f"{year}-01-01" and last == f"{year}-12-31"
    fact(f"year_{year}_date_coverage", f"first={first}; last={last}; full_calendar_year_by_endpoints={str(full_calendar_year_by_endpoints).lower()}")
    fact(f"year_{year}_all_crash_rows", int(year_mask.sum()))
    fact(f"year_{year}_SUV_crash_rows_before_outcome_missingness", int((year_mask & has_suv).sum()))
    fact(f"year_{year}_regular_car_crash_rows_before_outcome_missingness", int((year_mask & has_car).sum()))
    fact(f"year_{year}_SUV_and_car_overlap_rows", int((year_mask & has_suv & has_car).sum()))
    fact(f"year_{year}_SUV_or_regular_car_union_rows", int((year_mask & population).sum()))
    for column in type_columns:
        fact(
            f"year_{year}_{column}_missing_or_unknown_or_default_rows_before_type_filter",
            int((year_mask & normalized[column]).sum()),
        )
    for column in outcome_columns:
        missing = df[column].isna()
        fact(
            f"year_{year}_{column}_missing_rows_in_SUV_or_car_population",
            int((year_mask & population & missing).sum()),
        )
        fact(
            f"year_{year}_{column}_missing_rows_in_SUV_group",
            int((year_mask & has_suv & missing).sum()),
        )
        fact(
            f"year_{year}_{column}_missing_rows_in_regular_car_group",
            int((year_mask & has_car & missing).sum()),
        )

partial_years = []
for year in sorted(df.loc[valid_year_rows, "year"].unique().astype(int)):
    year_dates = df.loc[df["year"].eq(year), "crash_date"]
    if year_dates.min().date().isoformat() != f"{year}-01-01" or year_dates.max().date().isoformat() != f"{year}-12-31":
        partial_years.append(year)
fact("partial_calendar_years_by_first_last_dates", ",".join(map(str, partial_years)) if partial_years else "none")

pd.DataFrame(records).to_csv(out / f"check_{plan_id}.csv", index=False)
