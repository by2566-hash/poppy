import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN_TOKENS = {"UNKNOWN", "UNKN", "UNSPECIFIED", "NOT REPORTED", "N/A", "NA", "NONE"}


def append_fact(facts, fact, value):
    facts.append({"fact": fact, "value": str(value)})


def main():
    con = duckdb.connect()
    for plan_id, outcome_column in [(1, "number_of_persons_injured"),
                                    (2, "number_of_persons_injured"),
                                    (3, "number_of_persons_killed")]:
        plan_path = OUT / f"plan_{plan_id}.json"
        plan = json.loads(plan_path.read_text())
        # Read only the date, vehicle-type grouping fields, and this framing's outcome field.
        columns = ["crash_date", *TYPE_COLUMNS, outcome_column]
        query = f"SELECT {', '.join(columns)} FROM read_parquet(?)"
        df = con.execute(query, [str(PARQUET)]).fetchdf()
        df["crash_date"] = pd.to_datetime(df["crash_date"])
        df["year"] = df["crash_date"].dt.year
        facts = []

        append_fact(facts, "file.rows", len(df))
        append_fact(facts, "column.crash_date.rows_missing", int(df["crash_date"].isna().sum()))
        append_fact(facts, "column.crash_date.rows_default_sentinel", int(df["crash_date"].dt.date.isin([pd.Timestamp("1900-01-01").date(), pd.Timestamp("1970-01-01").date()]).sum()))
        append_fact(facts, "file.first_crash_date", df["crash_date"].min().date())
        append_fact(facts, "file.last_crash_date", df["crash_date"].max().date())
        years = sorted(df["year"].unique().tolist())
        full_years = []
        for year in years:
            yr = df[df["year"] == year]
            minimum = yr["crash_date"].min().date()
            maximum = yr["crash_date"].max().date()
            full = minimum == pd.Timestamp(year=year, month=1, day=1).date() and maximum == pd.Timestamp(year=year, month=12, day=31).date()
            append_fact(facts, f"year.{year}.rows_all_crashes", len(yr))
            append_fact(facts, f"year.{year}.observed_date_range", f"{minimum} through {maximum}")
            append_fact(facts, f"year.{year}.calendar_coverage", "complete by observed date endpoints" if full else "partial by observed date endpoints")
            if full:
                full_years.append(year)

        df = df[df["year"].isin(full_years)].copy()
        for column in TYPE_COLUMNS:
            normalized = df[column].fillna("").astype(str).str.strip().str.upper()
            missing = normalized.eq("") | normalized.isin(UNKNOWN_TOKENS)
            append_fact(facts, f"column.{column}.rows_missing_or_unknown", int(missing.sum()))
            append_fact(facts, f"column.{column}.rows_blank_or_null", int(normalized.eq("").sum()))
            append_fact(facts, f"column.{column}.rows_unknown_marker", int(normalized.isin(UNKNOWN_TOKENS).sum()))
            append_fact(facts, f"column.{column}.rows_OTHER_default", int(normalized.eq("OTHER").sum()))

        values = df[TYPE_COLUMNS].fillna("").astype(str).apply(lambda col: col.str.strip().str.upper())
        suv = values.apply(lambda col: col.str.contains(r"SUV|SPORT\s+UTILITY", regex=True), axis=0).any(axis=1)
        car = values.apply(lambda col: col.str.contains(r"SEDAN|PASSENGER\s+VEHICLE", regex=True), axis=0).any(axis=1)
        df["vehicle_group"] = "neither recognized"
        df.loc[suv & ~car, "vehicle_group"] = "SUV-coded"
        df.loc[car & ~suv, "vehicle_group"] = "regular-car-coded"
        df.loc[suv & car, "vehicle_group"] = "both SUV- and car-coded"

        append_fact(facts, "population.complete_years", ", ".join(map(str, full_years)) if full_years else "none")
        append_fact(facts, "population.rows_in_complete_years_all_crashes", len(df))
        for year in full_years:
            year_df = df[df["year"] == year]
            for group in ["SUV-coded", "regular-car-coded", "both SUV- and car-coded", "neither recognized"]:
                append_fact(facts, f"year.{year}.rows_{group.replace(' ', '_')}", int((year_df["vehicle_group"] == group).sum()))

        compared = df[df["vehicle_group"].isin(["SUV-coded", "regular-car-coded"])]
        outcome_missing = compared[outcome_column].isna()
        append_fact(facts, f"column.{outcome_column}.rows_missing_in_comparison_population", int(outcome_missing.sum()))
        append_fact(facts, "population.comparison_rows_before_outcome_missing_filter", len(compared))
        append_fact(facts, "population.comparison_rows_dropped_for_missing_outcome", int(outcome_missing.sum()))
        usable = compared[~outcome_missing]
        append_fact(facts, "population.comparison_rows_after_outcome_missing_filter", len(usable))
        for year in full_years:
            year_df = usable[usable["year"] == year]
            append_fact(facts, f"year.{year}.rows_comparison_usable_total", len(year_df))
            for group in ["SUV-coded", "regular-car-coded"]:
                append_fact(facts, f"year.{year}.rows_comparison_usable_{group.replace('-', '_')}", int((year_df["vehicle_group"] == group).sum()))

        pd.DataFrame(facts, columns=["fact", "value"]).to_csv(OUT / f"check_{plan_id}.csv", index=False)

    con.close()


if __name__ == "__main__":
    main()
