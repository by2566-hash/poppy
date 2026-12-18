from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = {"", "unknown", "unspecified", "not specified", "not applicable", "n/a", "na", "null", "none"}
DEFAULTS = {"unspecified", "not specified", "unknown", "not applicable", "n/a", "na"}

con = duckdb.connect()
data = str(ROOT / "data" / "crashes.parquet").replace("'", "''")
base = con.execute(
    f"""SELECT crash_date, {', '.join(FACTORS)}
        FROM read_parquet('{data}')
        WHERE crash_date >= DATE '2013-01-01'"""
).df()
base["year"] = pd.to_datetime(base["crash_date"]).dt.year
base["crash_date"] = pd.to_datetime(base["crash_date"])
years = sorted(base["year"].dropna().unique().astype(int).tolist())
records = []


def add(fact, value):
    records.append({"fact": str(fact), "value": str(value)})


add("year_range_in_plan", f"2013 through {max(years)}; calendar years only")
add("partial_year_rule", "A year with observed minimum date after January 1 or maximum date before December 31 is partial; file date coverage is not assumed complete beyond its observed dates.")
for year in years:
    yr = base.loc[base["year"] == year]
    add(f"population_rows_year_{year}", len(yr))
    add(f"observed_date_bounds_year_{year}", f"{yr['crash_date'].min().date()} through {yr['crash_date'].max().date()}")

for col in FACTORS:
    normalized = base[col].astype("string").str.strip().str.lower()
    impossible = normalized.str.fullmatch(r"\d+(?:\.\d+)?", na=False)
    missing = base[col].isna() | normalized.isin(UNKNOWN) | impossible
    default = normalized.isin(DEFAULTS)
    add(f"column_{col}_rows_in_years", len(base))
    add(f"column_{col}_missing_unknown_or_impossible_rows_in_years", int(missing.sum()))
    add(f"column_{col}_impossible_numeric_rows_in_years", int(impossible.sum()))
    add(f"column_{col}_default_rows_in_years", int(default.sum()))
    # All distinct recorded values are retained in the check to expose unexpected/impossible entries.
    for year in years:
        mask = base["year"] == year
        ymissing = missing[mask]
        add(f"column_{col}_year_{year}_missing_unknown_or_impossible_rows", int(ymissing.sum()))
        add(f"column_{col}_year_{year}_missing_unknown_or_impossible_share", f"{ymissing.mean():.8f}")
        for value, count in base.loc[mask, col].value_counts(dropna=False).items():
            label = "<NULL>" if pd.isna(value) else str(value)
            add(f"column_{col}_year_{year}_recorded_value_{label}", int(count))

for plan_id in (1, 2):
    pd.DataFrame(records).to_csv(OUT / f"check_{plan_id}.csv", index=False)
