import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = {"", "unknown", "unspecified", "n/a", "na", "not applicable", "not recorded"}


def q(identifier):
    return '"' + identifier.replace('"', '""') + '"'


def main():
    con = duckdb.connect()
    con.execute("SET threads=4")
    path = str(DATA).replace("'", "''")
    select = ", ".join(q(c) for c in ["crash_date", *FACTORS])
    rows = con.execute(f"SELECT {select} FROM read_parquet('{path}')").fetchdf()
    rows["crash_date"] = pd.to_datetime(rows["crash_date"], errors="coerce")
    rows["year"] = rows["crash_date"].dt.year
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": value})

    all_years = sorted(int(y) for y in rows["year"].dropna().unique())
    add("date_rows_without_a_calendar_year", int(rows["year"].isna().sum()))
    for year in all_years:
        yr = rows[rows["year"] == year]
        dates = yr["crash_date"].dropna()
        start = pd.Timestamp(year=year, month=1, day=1)
        end = pd.Timestamp(year=year, month=12, day=31)
        partial = not (len(dates) and dates.min() == start and dates.max() == end)
        add(f"year_{year}_population_rows", int(len(yr)))
        add(f"year_{year}_observed_date_range", f"{dates.min().date() if len(dates) else 'none'} to {dates.max().date() if len(dates) else 'none'}")
        add(f"year_{year}_calendar_year_partial_by_observed_endpoints", str(partial).lower())
        any_alcohol = pd.Series(False, index=yr.index)
        for col in FACTORS:
            raw = yr[col]
            text = raw.astype("string").str.strip()
            normalized = text.str.casefold()
            missing = raw.isna() | normalized.isin(UNKNOWN)
            alcohol = text.str.contains("alcohol", case=False, na=False)
            any_alcohol |= alcohol
            add(f"year_{year}_{col}_missing_count", int(missing.sum()))
            add(f"year_{year}_{col}_missing_share", round(float(missing.mean()), 8) if len(yr) else None)
            add(f"year_{year}_{col}_alcohol_match_count", int(alcohol.sum()))
            # Category counts expose default-value concentration and year-to-year category changes.
            counts = text.fillna("<NULL>").value_counts(dropna=False)
            for value, count in counts.items():
                label = str(value)
                add(f"year_{year}_{col}_value_count::{label}", int(count))
        add(f"year_{year}_any_factor_alcohol_match_rows", int(any_alcohol.sum()))

    # Total population and pooled field checks are useful for readers comparing years.
    add("all_years_population_rows", int(rows["year"].notna().sum()))
    add("calendar_years_in_file", ",".join(map(str, all_years)))
    for col in FACTORS:
        text = rows[col].astype("string").str.strip()
        missing = rows[col].isna() | text.str.casefold().isin(UNKNOWN)
        add(f"all_years_{col}_missing_count", int(missing.sum()))
        add(f"all_years_{col}_missing_share", round(float(missing.mean()), 8) if len(rows) else None)
    pd.DataFrame(facts).to_csv(OUT / "check_1.csv", index=False)
    pd.DataFrame(facts).to_csv(OUT / "check_2.csv", index=False)


if __name__ == "__main__":
    main()
