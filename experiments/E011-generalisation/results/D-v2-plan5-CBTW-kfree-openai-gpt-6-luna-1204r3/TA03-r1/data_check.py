import calendar
import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = {"", "unknown", "unspecified", "not reported", "not known", "n/a", "na", "null"}

con = duckdb.connect()
cols = ", ".join(["crash_date"] + FACTORS)
df = con.execute(
    f"SELECT {cols} FROM read_parquet(?) WHERE crash_date >= DATE '2013-01-01'",
    [str(DATA)],
).fetchdf()
df["crash_date"] = pd.to_datetime(df["crash_date"])
df["year"] = df["crash_date"].dt.year
facts = []


def add(fact, value):
    facts.append({"fact": fact, "value": value})


add("population_rows_2013_plus", len(df))
add(
    "crash_date_missing_rows_in_file_before_year_filter",
    int(con.execute("SELECT count(*) FROM read_parquet(?) WHERE crash_date IS NULL", [str(DATA)]).fetchone()[0]),
)
years = sorted(df["year"].dropna().unique().astype(int))
for year in years:
    ydf = df[df["year"] == year]
    count = len(ydf)
    min_date = ydf["crash_date"].min().date().isoformat()
    max_date = ydf["crash_date"].max().date().isoformat()
    full_start = f"{year}-01-01"
    full_end = f"{year}-12-{calendar.monthrange(year, 12)[1]:02d}"
    complete = min_date == full_start and max_date == full_end
    add(f"year_{year}_population_rows", count)
    add(f"year_{year}_date_coverage", f"{min_date} through {max_date}; {'complete calendar year' if complete else 'partial calendar year'}")
    add(f"year_{year}_partial_calendar_year", "no" if complete else "yes")
    for col in FACTORS:
        raw = ydf[col]
        normalized = raw.astype("string").str.strip().str.lower()
        missing = raw.isna() | normalized.isin(UNKNOWN)
        add(f"year_{year}_{col}_rows_missing_any_form", int(missing.sum()))
        add(f"year_{year}_{col}_share_missing_any_form", f"{missing.mean():.8f}")
        add(f"year_{year}_{col}_unsafe_speed_rows", int((normalized == "unsafe speed").sum()))
        for value, n in raw.astype("string").fillna("<NULL>").value_counts(dropna=False).items():
            add(f"year_{year}_{col}_value_{json.dumps(str(value), ensure_ascii=False)}_rows", int(n))
        # Report likely default/unknown buckets separately from ordinary missing values.
        for default in ["Unspecified", "Unknown"]:
            n = int((raw.astype("string").str.strip().str.casefold() == default.casefold()).sum())
            if n:
                add(f"year_{year}_{col}_default_{default}_rows", n)

for col in FACTORS:
    raw = df[col]
    normalized = raw.astype("string").str.strip().str.lower()
    missing = raw.isna() | normalized.isin(UNKNOWN)
    add(f"all_years_{col}_rows_missing_any_form", int(missing.sum()))
    add(f"all_years_{col}_share_missing_any_form", f"{missing.mean():.8f}")
    for default in ["Unspecified", "Unknown"]:
        n = int((raw.astype("string").str.strip().str.casefold() == default.casefold()).sum())
        if n:
            add(f"all_years_{col}_default_{default}_rows", n)

pd.DataFrame(facts).to_csv(OUT / "check_1.csv", index=False)
pd.DataFrame(facts).to_csv(OUT / "check_2.csv", index=False)
