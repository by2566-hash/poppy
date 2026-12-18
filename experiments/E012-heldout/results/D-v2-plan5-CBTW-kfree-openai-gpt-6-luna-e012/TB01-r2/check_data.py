import json
from pathlib import Path
import re

import duckdb
import pandas as pd


DATA = Path("data/crashes.parquet")
OUT = Path("out")
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = {"", "unknown", "unspecified", "unk", "n/a", "n.a.", "na", "none", "null", "not known", "not reported", "not applicable", "not available", "no data", "no information", "?"}


def norm(value):
    if value is None or pd.isna(value):
        return None
    value = str(value).strip()
    return value or ""


def missing_or_impossible(value):
    return value is None or value.lower() in UNKNOWN or re.fullmatch(r"[+-]?\d+(?:\.\d+)?", value) is not None


con = duckdb.connect()
df = con.execute(
    "SELECT crash_date, " + ", ".join(TYPE_COLS) + f" FROM read_parquet('{DATA.as_posix()}')"
).fetchdf()
df["crash_date"] = pd.to_datetime(df["crash_date"], errors="coerce")
df["year"] = df["crash_date"].dt.year
for col in TYPE_COLS:
    df[col] = df[col].map(norm)

facts = []


def add(fact, value):
    facts.append({"fact": fact, "value": str(value)})


valid = df[df["year"].notna()].copy()
valid["year"] = valid["year"].astype(int)
years = sorted(valid["year"].unique().tolist())
add("all_rows_in_file", len(df))
add("rows_without_valid_crash_date_year_excluded", int(df["year"].isna().sum()))
add("population_rows_with_valid_crash_date_year", len(valid))
for year in years:
    count = int((valid["year"] == year).sum())
    add(f"population_rows_year_{year}", count)

min_date = valid["crash_date"].min()
max_date = valid["crash_date"].max()
add("crash_date_min", min_date.date().isoformat())
add("crash_date_max", max_date.date().isoformat())
for year, date, is_first in [(years[0], min_date, True), (years[-1], max_date, False)]:
    start = pd.Timestamp(year=year, month=1, day=1)
    end = pd.Timestamp(year=year, month=12, day=31)
    expected = start if is_first else end
    covered = (date == expected)
    add(f"year_{year}_endpoint_coverage", f"{'complete endpoint' if covered else 'partial at file boundary'}; observed endpoint {date.date().isoformat()}, expected {expected.date().isoformat()}")

for col in TYPE_COLS:
    values = valid[col]
    missing = values.map(missing_or_impossible)
    add(f"{col}_missing_unknown_or_impossible_rows_all_years", int(missing.sum()))
    add(f"{col}_missing_unknown_or_impossible_share_all_years", f"{missing.mean():.6f}")
    default_values = values.map(lambda x: x is not None and (x.lower() in UNKNOWN or x == "0"))
    add(f"{col}_default_or_unknown_pileup_rows", int(default_values.sum()))
    add(f"{col}_numeric_impossible_value_rows", int(values.map(lambda x: x is not None and re.fullmatch(r"[+-]?\d+(?:\.\d+)?", x) is not None).sum()))
    add(f"{col}_literal_zero_default_rows", int((values == "0").sum()))
    for year in years:
        yr = valid[valid["year"] == year][col]
        yr_missing = yr.map(missing_or_impossible)
        add(f"{col}_year_{year}_missing_unknown_or_impossible_share", f"{yr_missing.mean():.6f}")

    labels = sorted({x for x in values if x is not None and "bus" in x.lower()})
    for label in labels:
        add(f"{col}_selected_bus_label_{label}_rows_all_years", int((values.str.lower() == label.lower()).sum()))
        for year in years:
            yr = valid[valid["year"] == year][col]
            add(f"{col}_selected_bus_label_{label}_rows_year_{year}", int((yr.str.lower() == label.lower()).sum()))

known_any = valid[TYPE_COLS].apply(
    lambda row: any(not missing_or_impossible(value) for value in row), axis=1
)
bus_any = valid[TYPE_COLS].apply(
    lambda row: any(value is not None and "bus" in value.lower() for value in row), axis=1
)
unknown_all = ~known_any
add("rows_all_five_vehicle_types_missing_unknown_or_impossible_all_years", int(unknown_all.sum()))
add("rows_all_five_vehicle_types_missing_unknown_or_impossible_share_all_years", f"{unknown_all.mean():.6f}")
add("plan_2_known_type_population_rows_all_years", int(known_any.sum()))
add("rows_with_any_bus_label_all_years", int(bus_any.sum()))
for year in years:
    select = valid["year"] == year
    add(f"rows_all_five_vehicle_types_missing_unknown_or_impossible_year_{year}", int((unknown_all & select).sum()))
    add(f"rows_all_five_vehicle_types_missing_unknown_or_impossible_share_year_{year}", f"{unknown_all[select].mean():.6f}")
    add(f"plan_2_known_type_population_rows_year_{year}", int((known_any & select).sum()))
    add(f"rows_with_any_bus_label_year_{year}", int((bus_any & select).sum()))

pd.DataFrame(facts).to_csv(OUT / "check_1.csv", index=False)
pd.DataFrame(facts).to_csv(OUT / "check_2.csv", index=False)
