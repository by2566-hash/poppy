import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
MISSING_TOKENS = {"", "UNKNOWN", "UNK", "UNSPECIFIED", "NOT ENTERED", "N/A", "NA", "NULL"}
DEFAULT_TOKENS = {"UNKNOWN", "UNK", "UNSPECIFIED", "NOT ENTERED", "N/A", "NA"}


def main():
    con = duckdb.connect()
    con.execute("SET TimeZone='UTC'")
    rows = con.execute(
        f"SELECT crash_date, {', '.join(VEHICLE_COLUMNS)} FROM read_parquet(?)",
        [str(DATA)],
    ).df()
    rows["crash_date"] = pd.to_datetime(rows["crash_date"], errors="coerce")
    rows["year"] = rows["crash_date"].dt.year
    all_years = sorted(int(y) for y in rows["year"].dropna().unique())
    final_years = [year for year in all_years if year not in {2012, 2026}]
    final_rows = rows.loc[rows["year"].isin(final_years)].copy()

    for plan_id in (1, 2):
        facts = []

        def add(fact, value):
            facts.append({"fact": fact, "value": value})

        add("population_rows_all_years_with_valid_crash_date", int(rows["year"].notna().sum()))
        add("final_comparable_years_after_partial_endpoint_exclusion", ", ".join(map(str, final_years)))
        add("population_rows_final_comparable_years", len(final_rows))
        add("rows_with_missing_or_impossible_crash_date", int(rows["year"].isna().sum()))
        add("calendar_years_present", ", ".join(map(str, all_years)))
        for year in all_years:
            year_rows = rows.loc[rows["year"] == year]
            add(f"population_rows_year_{year}", len(year_rows))
            dates = year_rows["crash_date"].dropna()
            first = dates.min().date().isoformat()
            last = dates.max().date().isoformat()
            full_calendar_year = first == f"{year}-01-01" and last == f"{year}-12-31"
            add(f"date_coverage_year_{year}", f"{first} through {last}; {'full calendar-year endpoints observed' if full_calendar_year else 'PARTIAL calendar-year coverage'}")

        for column in VEHICLE_COLUMNS:
            normalized = final_rows[column].astype("string").str.strip().str.upper()
            missing = final_rows[column].isna() | normalized.isin(MISSING_TOKENS)
            default = normalized.isin(DEFAULT_TOKENS)
            add(f"{column}_rows_missing_or_unknown_form", int(missing.sum()))
            add(f"{column}_rows_at_unknown_default_sentinel", int(default.sum()))
            add(f"{column}_impossible_value_assessment", "Not determinable: supplied schema has no allowed vehicle-code dictionary.")

        normalized_codes = pd.DataFrame(
            {column: final_rows[column].astype("string").str.strip().str.upper() for column in VEHICLE_COLUMNS}
        )
        missing_codes = normalized_codes.isna() | normalized_codes.isin(MISSING_TOKENS)
        add("rows_all_vehicle_type_slots_missing_or_unknown_form", int(missing_codes.all(axis=1).sum()))
        add("rows_with_at_least_one_vehicle_type_slot_at_unknown_default_sentinel", int(normalized_codes.isin(DEFAULT_TOKENS).any(axis=1).sum()))

        pd.DataFrame(facts).to_csv(OUT / f"check_{plan_id}.csv", index=False)


if __name__ == "__main__":
    main()
