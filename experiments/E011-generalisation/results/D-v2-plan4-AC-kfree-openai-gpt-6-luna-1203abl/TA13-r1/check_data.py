import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
UNKNOWN = {"", "unknown", "unk", "unspecified", "n/a", "na", "null", "none", "not known"}
DEFAULTS = {"0", "00000", "99999"}


def normalized_zip(value):
    if pd.isna(value):
        return None
    text = str(value).strip()
    if text.endswith(".0") and text[:-2].isdigit():
        text = text[:-2]
    return text


def zip_status(value):
    text = normalized_zip(value)
    if text is None or text.lower() in UNKNOWN:
        return "missing_or_unknown"
    if text in DEFAULTS:
        return "default"
    if len(text) != 5 or not text.isdigit():
        return "impossible"
    numeric = int(text)
    # A five-digit ZIP outside the broad NYC ZIP range is not usable for a NYC ZIP comparison.
    if not 10000 <= numeric <= 11699:
        return "impossible"
    return "usable"


for option_id, outcome_column in [
    (1, None),
    (2, "number_of_persons_injured"),
    (3, "number_of_persons_killed"),
]:
    columns = ["crash_date", "zip_code"] + ([outcome_column] if outcome_column else [])
    query = f"SELECT {', '.join(columns)} FROM read_parquet(?)"
    frame = duckdb.connect().execute(query, [str(DATA)]).df()
    frame["crash_date"] = pd.to_datetime(frame["crash_date"], errors="coerce")
    frame["year"] = frame["crash_date"].dt.year
    frame["zip_status"] = frame["zip_code"].map(zip_status)
    dated = frame[frame["year"].notna()].copy()
    usable = dated[dated["zip_status"] == "usable"]
    final_period = dated[dated["year"].between(2013, 2025)].copy()
    final_usable = final_period[final_period["zip_status"] == "usable"]

    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    add("rows_all_file", len(frame))
    add("rows_missing_crash_date_no_assignable_year", frame["year"].isna().sum())
    add("rows_with_date_in_plan_years_before_zip_filter", len(dated))
    add("zip_missing_or_unknown_rows_before_zip_filter", (dated["zip_status"] == "missing_or_unknown").sum())
    add("zip_default_rows_before_zip_filter", (dated["zip_status"] == "default").sum())
    add("zip_impossible_or_outside_broad_NYC_range_rows_before_zip_filter", (dated["zip_status"] == "impossible").sum())
    add("zip_usable_rows_after_zip_filter", len(usable))
    add("zip_rows_excluded_by_filter", len(dated) - len(usable))
    for status in ["missing_or_unknown", "default", "impossible", "usable"]:
        add(f"zip_distinct_values_status_{status}", dated.loc[dated["zip_status"] == status, "zip_code"].nunique(dropna=True))

    for year, group in dated.groupby("year", sort=True):
        year_int = int(year)
        first = group["crash_date"].min().date()
        last = group["crash_date"].max().date()
        start = pd.Timestamp(year=year_int, month=1, day=1).date()
        end = pd.Timestamp(year=year_int, month=12, day=31).date()
        partial = first > start or last < end
        add(f"year_{year_int}_rows_before_zip_filter", len(group))
        add(f"year_{year_int}_zip_usable_rows", (group["zip_status"] == "usable").sum())
        add(f"year_{year_int}_date_coverage", f"{first} through {last}; {'partial' if partial else 'full calendar bounds'}")
        if 2013 <= year_int <= 2025:
            add(f"year_{year_int}_final_period_rows_before_zip_filter", len(group))
            add(f"year_{year_int}_final_period_zip_usable_rows", (group["zip_status"] == "usable").sum())
    add("final_period_years", "2013-2025 inclusive; complete calendar bounds")
    add("final_period_rows_before_zip_filter", len(final_period))
    add("final_period_zip_missing_or_unknown_rows_before_zip_filter", (final_period["zip_status"] == "missing_or_unknown").sum())
    add("final_period_zip_default_rows_before_zip_filter", (final_period["zip_status"] == "default").sum())
    add("final_period_zip_impossible_rows_before_zip_filter", (final_period["zip_status"] == "impossible").sum())
    add("final_period_zip_usable_rows_after_zip_filter", len(final_usable))
    add("final_period_zip_rows_excluded_by_filter", len(final_period) - len(final_usable))
    add("final_population_zip_missing_or_unknown_rows_after_filter", (final_usable["zip_status"] == "missing_or_unknown").sum())
    add("final_population_zip_default_rows_after_filter", (final_usable["zip_status"] == "default").sum())
    add("final_population_zip_impossible_rows_after_filter", (final_usable["zip_status"] == "impossible").sum())
    add("final_population_distinct_usable_ZIP_codes", final_usable["zip_code"].map(normalized_zip).nunique())
    if outcome_column:
        add(f"{outcome_column}_missing_rows_in_final_ZIP_population_and_years", final_usable[outcome_column].isna().sum())

    pd.DataFrame(facts).to_csv(OUT / f"check_{option_id}.csv", index=False)
    print(f"check_{option_id}: {len(facts)} facts")
