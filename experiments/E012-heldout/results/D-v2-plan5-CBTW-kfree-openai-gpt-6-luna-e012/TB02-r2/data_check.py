import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "data" / "crashes.parquet"
YEARS = range(2012, 2026)
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
TARGET = "Aggressive Driving/Road Rage"
MISSING = {"", "unspecified", "unknown", "not known", "not reported", "n/a", "na", "none", "null", "1", "80", "illnes"}

con = duckdb.connect()
columns = ["crash_date", *FACTORS]
quoted_columns = ", ".join(f'"{c}"' for c in columns)
df = con.execute(
    f"SELECT {quoted_columns} FROM read_parquet(?) "
    "WHERE crash_date >= DATE '2012-01-01' AND crash_date < DATE '2026-01-01'",
    [str(DATA)],
).fetchdf()
df["year"] = df["crash_date"].dt.year

facts = []


def add(fact, value):
    facts.append({"fact": fact, "value": str(value)})


year_counts = df.groupby("year").size().to_dict()
add("population_rows_2012_2025", len(df))
add("population_rows_2013_2025", int(df["year"].between(2013, 2025).sum()))
for year in YEARS:
    year_df = df[df["year"] == year]
    add(f"population_rows_{year}", len(year_df))
    if len(year_df):
        first = year_df["crash_date"].min().date().isoformat()
        last = year_df["crash_date"].max().date().isoformat()
        partial = first != f"{year}-01-01" or last != f"{year}-12-31"
        add(f"coverage_{year}", f"{first} through {last}; partial-year={str(partial).lower()}")
    else:
        add(f"coverage_{year}", "no rows")

for column in FACTORS:
    values = df[column].astype("string")
    normalized = values.str.strip().str.casefold()
    missing = values.isna() | normalized.isin(MISSING)
    add(f"{column}_missing_or_unknown_rows", int(missing.sum()))
    add(f"{column}_missing_or_unknown_share", f"{missing.mean():.6f}" if len(df) else "NA")
    add(f"{column}_impossible_or_misspelled_rows", int(normalized.isin({"1", "80", "illnes"}).sum()))
    for default in ["Unspecified", "Unknown"]:
        n = int((normalized == default.casefold()).sum())
        add(f"{column}_default_{default}_rows", n)
    add(f"{column}_target_value_rows", int((values == TARGET).sum()))
    category_counts = values.fillna("<NULL>").value_counts(dropna=False).to_dict()
    add(f"{column}_all_value_counts", json.dumps({str(k): int(v) for k, v in category_counts.items()}, sort_keys=True))
    for year in YEARS:
        yr = df[df["year"] == year]
        yr_values = yr[column].astype("string")
        yr_norm = yr_values.str.strip().str.casefold()
        yr_missing = yr_values.isna() | yr_norm.isin(MISSING)
        add(f"{column}_missing_or_unknown_share_{year}", f"{yr_missing.mean():.6f}" if len(yr) else "NA")
        add(f"{column}_impossible_or_misspelled_rows_{year}", int(yr_norm.isin({"1", "80", "illnes"}).sum()))
        add(f"{column}_target_value_rows_{year}", int((yr_values == TARGET).sum()))
        add(f"{column}_default_Unspecified_rows_{year}", int((yr_norm == "unspecified").sum()))

# Crash year is the only grouping value; report whether it is missing and the
# per-year row counts above provide the group sizes used by both framings.
add("crash_date_missing_rows_in_plan_years", int(df["crash_date"].isna().sum()))

with (ROOT / "check_1.csv").open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["fact", "value"])
    writer.writeheader()
    writer.writerows(facts)
with (ROOT / "check_2.csv").open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["fact", "value"])
    writer.writeheader()
    writer.writerows(facts)
