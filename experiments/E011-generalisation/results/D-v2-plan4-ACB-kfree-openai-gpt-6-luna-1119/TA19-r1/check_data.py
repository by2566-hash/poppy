import csv
import re
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
FACTORS = ["contributing_factor_vehicle_1"]
OUTCOMES = ["number_of_pedestrians_injured", "number_of_pedestrians_killed"]


def check_factor(series):
    text = series.astype("string").str.strip()
    lower = text.str.lower()
    null_mask = series.isna()
    blank_mask = text.eq("").fillna(False)
    unknown_mask = lower.isin(
        ["unknown", "unspecified", "not specified", "not reported", "not known", "n/a", "na"]
    ).fillna(False)
    numeric_mask = text.str.fullmatch(r"\d+").fillna(False)
    default_mask = lower.isin(["unspecified", "not specified", "not reported"]).fillna(False)
    return {
        "null": int(null_mask.sum()),
        "empty_or_whitespace": int(blank_mask.sum()),
        "unknown_or_unspecified_terms": int(unknown_mask.sum()),
        "impossible_numeric_labels": int(numeric_mask.sum()),
        "missing_any_form": int((null_mask | blank_mask | unknown_mask | numeric_mask).sum()),
        "unspecified_default_terms": int(default_mask.sum()),
        "impossible_labels_assessment": "not assessable: no allowed-value dictionary is supplied",
    }


def load_data():
    columns = ["crash_date", *OUTCOMES, *FACTORS]
    projection = ", ".join(f'"{name}"' for name in columns)
    return duckdb.sql(
        f"SELECT {projection} FROM read_parquet(?)", params=[str(PARQUET)]
    ).df()


def write_check(option_id, rows):
    with (OUT / f"check_{option_id}.csv").open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(rows)


def main():
    df = load_data()
    df["crash_date"] = pd.to_datetime(df["crash_date"], errors="coerce")
    df["year"] = df["crash_date"].dt.year
    injury = df[OUTCOMES[0]]
    death = df[OUTCOMES[1]]
    complete_outcomes = injury.notna() & death.notna()
    harmed = complete_outcomes & ((injury > 0) | (death > 0))

    full_years = df["year"].between(2013, 2025)
    option3_population = df.loc[full_years & harmed]
    for option_id, population in [(1, df), (2, df), (3, option3_population)]:
        rows = []
        rows.append({"fact": "population_rows_total", "value": len(population)})
        year_counts = population.groupby("year", dropna=False).size()
        for year, count in year_counts.items():
            label = "missing_year" if pd.isna(year) else str(int(year))
            rows.append({"fact": f"population_rows_year_{label}", "value": int(count)})

        if option_id < 3:
            checked_factor = df["contributing_factor_vehicle_1"]
            checked_rows = "all_population_rows"
        else:
            checked_factor = population["contributing_factor_vehicle_1"]
            checked_rows = "pedestrian_harm_population_rows"
        factor_facts = check_factor(checked_factor)
        for key, value in factor_facts.items():
            rows.append(
                {
                    "fact": f"contributing_factor_vehicle_1_{key}_{checked_rows}",
                    "value": value,
                }
            )

        if option_id in (1, 2):
            for col in OUTCOMES:
                rows.append(
                    {
                        "fact": f"{col}_missing_in_population_rows",
                        "value": int(population[col].isna().sum()),
                    }
                )
        else:
            for col in OUTCOMES:
                rows.append(
                    {
                        "fact": f"{col}_missing_before_filter_plan_year_rows",
                        "value": int(df.loc[full_years, col].isna().sum()),
                    }
                )
                rows.append(
                    {
                        "fact": f"{col}_missing_in_harm_population_rows",
                        "value": int(population[col].isna().sum()),
                    }
                )

        # Report observed calendar coverage only; no outcome values or sums are computed here.
        valid_dates = df["crash_date"].dropna()
        by_year = valid_dates.groupby(valid_dates.dt.year)
        for year, dates in by_year:
            first = dates.min().date().isoformat()
            last = dates.max().date().isoformat()
            full_first = f"{year}-01-01"
            full_last = f"{year}-12-31"
            if first != full_first or last != full_last:
                rows.append(
                    {
                        "fact": f"partial_year_coverage_{year}",
                        "value": f"{first} to {last}; not full calendar year",
                    }
                )
        if option_id == 3:
            rows.append(
                {
                    "fact": "excluded_partial_boundary_years",
                    "value": "2012 (2012-07-01 to 2012-12-31) and 2026 (2026-01-01 to 2026-06-11); both excluded from final plan",
                }
            )
        if df["crash_date"].isna().any():
            rows.append({"fact": "crash_date_missing_or_invalid_rows", "value": int(df["crash_date"].isna().sum())})
        write_check(option_id, rows)


if __name__ == "__main__":
    main()
