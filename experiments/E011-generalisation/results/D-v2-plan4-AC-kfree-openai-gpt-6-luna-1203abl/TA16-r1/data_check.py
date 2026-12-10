import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = {"", "unknown", "unspecified", "not entered", "not stated", "n/a", "na", "none", "null"}

columns = ["crash_date", *FACTORS]
quoted = ", ".join(f'"{name}"' for name in columns)
data = duckdb.connect().execute(
    f"SELECT {quoted} FROM read_parquet(?)", [str(ROOT / "data" / "crashes.parquet")]
).df()
data["crash_date"] = pd.to_datetime(data["crash_date"], errors="coerce")
valid_dates = data["crash_date"].notna()
dated = data.loc[valid_dates].copy()
dated["year"] = dated["crash_date"].dt.year
years = sorted(dated["year"].unique().tolist())
partial_years = []
for year in years:
    year_dates = dated.loc[dated["year"] == year, "crash_date"]
    if year_dates.min().date() != pd.Timestamp(year=year, month=1, day=1).date() or year_dates.max().date() != pd.Timestamp(year=year, month=12, day=31).date():
        partial_years.append(year)
complete_years = [year for year in years if year not in partial_years]
population = dated.loc[dated["year"].isin(complete_years)].copy()

for plan_id in (1, 2):
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    add("rows in final plan population (complete represented calendar years)", len(population))
    add("years retained as complete calendar years", ", ".join(map(str, complete_years)))
    add("rows excluded because their calendar year is partial", int((~dated["year"].isin(complete_years)).sum()))
    add("rows with missing or unparseable crash_date (outside annual population)", int((~valid_dates).sum()))
    for year in years:
        yr = dated.loc[dated["year"] == year]
        first = yr["crash_date"].min().date()
        last = yr["crash_date"].max().date()
        full_start = pd.Timestamp(year=year, month=1, day=1).date()
        full_end = pd.Timestamp(year=year, month=12, day=31).date()
        partial = first != full_start or last != full_end
        add(f"rows in {year}", len(yr))
        add(f"date coverage in {year}", f"{first} through {last}; partial boundary year={str(partial).lower()}")
        add(f"crash_date default-date rows in {year}", int(yr["crash_date"].dt.strftime("%Y-%m-%d").isin(["1900-01-01", "1970-01-01", "0001-01-01"]).sum()))

    # Filter-column quality is checked on every valid-date row before applying
    # the Alcohol Involvement matching filter.
    for col in FACTORS:
        values = population[col].astype("string").str.strip()
        normalized = values.str.casefold()
        missing_or_default = values.isna() | normalized.isin(UNKNOWN)
        add(f"{col} missing/unknown/default rows among final plan population", int(missing_or_default.sum()))
        add(f"{col} missing/unknown/default share among final plan population", f"{missing_or_default.mean():.6%}")

    all_factors_missing = pd.Series(True, index=population.index)
    for col in FACTORS:
        values = population[col].astype("string").str.strip().str.casefold()
        all_factors_missing &= values.isna() | values.isin(UNKNOWN)
    add("rows with all five contributing factors missing/unknown/default among final plan population", int(all_factors_missing.sum()))
    add("contributing-factor impossible-label assessment", "Cannot be determined from the supplied schema because it provides no allowed-value dictionary; counted null, blank, and common unknown/default tokens.")

    pd.DataFrame(facts, columns=["fact", "value"]).to_csv(OUT / f"check_{plan_id}.csv", index=False)
