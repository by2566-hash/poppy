import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
TEXT_UNKNOWN = {"", "0", "-", "?", "unknown", "unk", "unspecified", "not known", "not reported", "not applicable", "n/a", "na", "null", "none", "missing"}
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]


def missing_text(series):
    return series.isna() | series.astype("string").str.strip().str.casefold().isin(TEXT_UNKNOWN)


def fmt_count(n):
    return str(int(n))


def main():
    relevant = ["crash_date", "number_of_persons_killed", *TYPE_COLUMNS]
    df = duckdb.connect().execute(
        f"SELECT {', '.join(relevant)} FROM read_parquet(?)", [str(PARQUET)]
    ).df()
    dates = pd.to_datetime(df["crash_date"], errors="coerce")
    df["year"] = dates.dt.year
    years = sorted(int(y) for y in df["year"].dropna().unique())
    first_date, last_date = dates.min(), dates.max()
    partial_years = []
    for year in years:
        year_dates = dates[df["year"] == year]
        first_day, last_day = pd.Timestamp(year=year, month=1, day=1), pd.Timestamp(year=year, month=12, day=31)
        if year_dates.min() > first_day or year_dates.max() < last_day:
            partial_years.append(year)
    complete_years = [y for y in years if y not in partial_years]

    for idx in (1, 2, 3):
        plan_path = OUT / f"plan_{idx}.json"
        plan = json.loads(plan_path.read_text())
        # Exclude the partial first and last years identified in this initial coverage check.
        in_years = df["year"].isin(complete_years)
        base = df.loc[in_years].copy()
        truck_cols = []
        for col in TYPE_COLUMNS:
            normalized = base[col].astype("string").str.strip()
            truck_cols.append(normalized.str.contains("truck", case=False, regex=False, na=False))
        base["truck_code"] = pd.concat(truck_cols, axis=1).any(axis=1)
        killed = pd.to_numeric(base["number_of_persons_killed"], errors="coerce")
        base["fatal"] = killed.gt(0)
        plan_years = base

        if idx == 1:
            population = plan_years.loc[plan_years["fatal"] & plan_years["truck_code"]]
            population_description = "fatal truck-involved crashes"
        elif idx == 2:
            population = plan_years.loc[plan_years["fatal"]]
            population_description = "fatal crashes (denominator population)"
        else:
            population = plan_years.loc[plan_years["truck_code"]]
            population_description = "truck-involved crashes"

        facts = []

        def add(fact, value):
            facts.append({"fact": fact, "value": fmt_count(value) if isinstance(value, (int,)) else str(value)})

        add("Rows with missing or invalid crash_date (cannot assign a year)", dates.isna().sum())
        add("Years present", ",".join(str(y) for y in years))
        add("Complete calendar years", ",".join(str(y) for y in complete_years))
        add("Partial calendar years (observed date range does not cover Jan 1-Dec 31)", ",".join(str(y) for y in partial_years) or "none")
        add("First and last observed crash dates", f"{first_date.date()} to {last_date.date()}")
        add("Rows in plan years (complete calendar years only)", len(base))
        add(f"Rows in plan population: {population_description}", len(population))

        for year in complete_years:
            year_rows = base.loc[base["year"] == year]
            year_population = population.loc[population["year"] == year]
            add(f"Rows in year {year}", len(year_rows))
            add(f"Rows in plan population in year {year}", len(year_population))

        for col in TYPE_COLUMNS:
            absent = missing_text(base[col])
            add(f"{col}: missing/unknown rows before truck filter, all included years", absent.sum())
            # Vehicle codes with only whitespace or explicit unknown/default tokens are the checked default pile.
            add(f"{col}: blank/unknown default-token rows before truck filter, all included years", absent.sum())

        all_types_missing = pd.concat([missing_text(base[col]) for col in TYPE_COLUMNS], axis=1).all(axis=1)
        add("Rows with all five vehicle type slots missing/unknown, in plan years", all_types_missing.sum())
        if idx in (1, 2):
            add("Fatal crashes with all five vehicle type slots missing/unknown (truck status indeterminate)", (all_types_missing & base["fatal"]).sum())
        else:
            add("Truck-involved population rows with all five vehicle type slots missing/unknown", (all_types_missing.loc[population.index]).sum())

        if idx in (1, 2):
            killed_values = pd.to_numeric(base["number_of_persons_killed"], errors="coerce")
            invalid_killed = killed_values.isna() | killed_values.lt(0)
            add("number_of_persons_killed: missing/impossible rows before fatal-crash filter, all included years", invalid_killed.sum())
        else:
            pop_killed = pd.to_numeric(population["number_of_persons_killed"], errors="coerce")
            add("number_of_persons_killed: missing/impossible rows in truck-involved population (summed measure)", (pop_killed.isna() | pop_killed.lt(0)).sum())

        pd.DataFrame(facts, columns=["fact", "value"]).to_csv(OUT / f"check_{idx}.csv", index=False)


if __name__ == "__main__":
    main()
