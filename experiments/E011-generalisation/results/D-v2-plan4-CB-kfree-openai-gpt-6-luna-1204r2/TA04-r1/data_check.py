import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
FACTOR_COLUMNS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
SELECT_COLUMNS = ["crash_date", *FACTOR_COLUMNS]
MISSING_TOKENS = {
    "", "unknown", "unspecified", "not known", "not stated", "not reported",
    "not applicable", "n/a", "na", "none", "no data", "null", "nan",
}
DEFAULT_TOKENS = MISSING_TOKENS - {"", "null", "nan"}


def missing_value(value):
    return pd.isna(value) or str(value).strip().casefold() in MISSING_TOKENS


def default_value(value):
    return (not pd.isna(value)) and str(value).strip().casefold() in DEFAULT_TOKENS


def add(facts, fact, value):
    facts.append({"fact": fact, "value": str(value)})


def main():
    OUT.mkdir(exist_ok=True)
    query_columns = ", ".join(f'"{column}"' for column in SELECT_COLUMNS)
    df = duckdb.sql(
        f"SELECT {query_columns} FROM read_parquet('{(ROOT / 'data/crashes.parquet').as_posix()}')"
    ).df()
    df["crash_date"] = pd.to_datetime(df["crash_date"], errors="coerce")
    dated = df.loc[df["crash_date"].notna()].copy()
    dated["year"] = dated["crash_date"].dt.year
    years = sorted(dated["year"].unique().tolist())

    known = pd.DataFrame(
        {column: ~dated[column].map(missing_value) for column in FACTOR_COLUMNS},
        index=dated.index,
    )
    eligible = known.any(axis=1)

    for option_id in (1, 2):
        facts = []
        add(facts, "rows_missing_crash_date_all_source_rows", int(df["crash_date"].isna().sum()))
        add(facts, "years_in_plan", ",".join(map(str, years)))
        add(facts, "dated_rows_in_plan_years_before_plan_filters", len(dated))
        if years:
            start = dated["crash_date"].min()
            end = dated["crash_date"].max()
            add(facts, "file_first_crash_date", start.date().isoformat())
            add(facts, "file_last_crash_date", end.date().isoformat())
            add(facts, "first_year_partial_coverage", str(start.date() > pd.Timestamp(year=start.year, month=1, day=1).date()))
            add(facts, "last_year_partial_coverage", str(end.date() < pd.Timestamp(year=end.year, month=12, day=31).date()))
        else:
            add(facts, "file_first_crash_date", "no nonmissing crash_date")
            add(facts, "file_last_crash_date", "no nonmissing crash_date")

        add(facts, "plan_population_rows_in_plan_years", int(len(dated) if option_id == 1 else eligible.sum()))
        add(facts, "plan_population_rows_excluded_by_factor_availability", int((~eligible).sum()) if option_id == 2 else 0)
        add(facts, "plan_population_exclusion_definition", "Rows with no known contributing-factor code in any of slots 1-5" if option_id == 2 else "No factor-availability exclusion")

        for year in years:
            year_mask = dated["year"].eq(year)
            year_count = int(year_mask.sum())
            pop_count = int(year_mask.sum()) if option_id == 1 else int((year_mask & eligible).sum())
            year_dates = dated.loc[year_mask, "crash_date"]
            first_date = year_dates.min().date()
            last_date = year_dates.max().date()
            add(facts, f"year_{year}_dated_source_rows_before_plan_filters", year_count)
            add(facts, f"year_{year}_plan_population_rows", pop_count)
            add(facts, f"year_{year}_first_crash_date", first_date.isoformat())
            add(facts, f"year_{year}_last_crash_date", last_date.isoformat())
            add(facts, f"year_{year}_partial_coverage", str(first_date > pd.Timestamp(year=year, month=1, day=1).date() or last_date < pd.Timestamp(year=year, month=12, day=31).date()))
            if option_id == 2:
                add(facts, f"year_{year}_rows_excluded_by_factor_availability", int((year_mask & ~eligible).sum()))

        add(facts, "crash_date_missing_or_unusable_rows_all_source_rows", int(df["crash_date"].isna().sum()))
        for column in FACTOR_COLUMNS:
            missing_count = int(dated[column].map(missing_value).sum())
            default_count = int(dated[column].map(default_value).sum())
            add(facts, f"{column}_missing_or_unknown_rows_before_factor_filter", missing_count)
            add(facts, f"{column}_default_sentinel_rows_before_factor_filter", default_count)
            for year in years:
                year_rows = dated.loc[dated["year"].eq(year), column]
                add(facts, f"year_{year}_{column}_missing_or_unknown_rows_before_factor_filter", int(year_rows.map(missing_value).sum()))
                add(facts, f"year_{year}_{column}_default_sentinel_rows_before_factor_filter", int(year_rows.map(default_value).sum()))

        pd.DataFrame(facts).to_csv(OUT / f"check_{option_id}.csv", index=False)


if __name__ == "__main__":
    main()
