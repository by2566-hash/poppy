from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
PARQUET = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = {
    "",
    "0",
    "-",
    "NA",
    "N/A",
    "NONE",
    "NULL",
    "UNKNOWN",
    "UNSPECIFIED",
    "NOT SPECIFIED",
    "NOT REPORTED",
    "NOT PROVIDED",
    "NOT AVAILABLE",
}
FINAL_YEARS = list(range(2016, 2026))


def code_is_missing(value):
    if pd.isna(value):
        return True
    return str(value).strip().upper() in UNKNOWN


def classify(value):
    text = "" if pd.isna(value) else str(value).strip().upper()
    suv = "SUV" in text or "SPORT UTILITY" in text
    sedan = "SEDAN" in text
    return suv, sedan


def add(facts, fact, value):
    facts.append({"fact": fact, "value": str(value)})


def main():
    for option_id in (1, 2):
        previous = OUT / f"check_{option_id}.csv"
        screening = OUT / f"screening_check_{option_id}.csv"
        if previous.exists() and not screening.exists():
            pd.read_csv(previous).to_csv(screening, index=False)

    for option_id, outcome in [(1, "number_of_persons_injured"), (2, "number_of_persons_killed")]:
        con = duckdb.connect()
        selected = ["crash_date", *VEHICLE_COLUMNS, outcome]
        projection = ", ".join(selected)
        data = con.execute(
            f"SELECT {projection} FROM read_parquet(?) WHERE crash_date >= DATE '2016-01-01' AND crash_date < DATE '2026-01-01'",
            [str(PARQUET)],
        ).df()
        missing_dates = con.execute(
            "SELECT COUNT(*) FROM read_parquet(?) WHERE crash_date IS NULL",
            [str(PARQUET)],
        ).fetchone()[0]
        con.close()

        data["crash_date"] = pd.to_datetime(data["crash_date"], errors="coerce")
        valid_dates = data.loc[data["crash_date"].notna()].copy()
        valid_dates["year"] = valid_dates["crash_date"].dt.year
        for col in VEHICLE_COLUMNS:
            valid_dates[col + "_missing"] = valid_dates[col].map(code_is_missing)
            valid_dates[col + "_default"] = valid_dates[col].map(
                lambda value: not pd.isna(value) and str(value).strip().upper() in UNKNOWN
            )

        any_suv = []
        any_sedan = []
        for row in valid_dates[VEHICLE_COLUMNS].itertuples(index=False, name=None):
            classified = [classify(value) for value in row]
            any_suv.append(any(suv for suv, _ in classified))
            any_sedan.append(any(sedan for _, sedan in classified))
        valid_dates["any_suv"] = any_suv
        valid_dates["any_sedan"] = any_sedan
        valid_dates["comparison_group"] = "outside_comparison"
        valid_dates.loc[valid_dates.any_suv & ~valid_dates.any_sedan, "comparison_group"] = "SUV-only"
        valid_dates.loc[valid_dates.any_sedan & ~valid_dates.any_suv, "comparison_group"] = "sedan-only"
        valid_dates.loc[valid_dates.any_suv & valid_dates.any_sedan, "comparison_group"] = "both_types"
        included = valid_dates.loc[valid_dates.comparison_group.isin(["SUV-only", "sedan-only"])].copy()

        all_years = sorted(valid_dates.year.unique())
        partial_years = []
        year_ranges = {}
        for year, frame in valid_dates.groupby("year"):
            minimum = frame.crash_date.min().date().isoformat()
            maximum = frame.crash_date.max().date().isoformat()
            expected_start = f"{year}-01-01"
            expected_end = f"{year}-12-31"
            is_partial = minimum != expected_start or maximum != expected_end
            if is_partial:
                partial_years.append(int(year))
            year_ranges[int(year)] = (minimum, maximum, is_partial)

        facts = []
        add(facts, "rows_with_missing_crash_date_filter_value", int(missing_dates))
        add(facts, "valid_crash_date_years", ", ".join(map(str, all_years)))
        add(facts, "partial_calendar_years_by_observed_min_max_date", ", ".join(map(str, partial_years)) or "none")
        for year in FINAL_YEARS:
            minimum, maximum, is_partial = year_ranges[int(year)]
            add(facts, f"year_{year}_observed_date_range", f"{minimum} to {maximum}; partial_by_endpoints={is_partial}")
            year_rows = valid_dates.loc[valid_dates.year.eq(year)]
            add(facts, f"year_{year}_rows_with_valid_date_before_vehicle_filter", len(year_rows))
            year_population = included.loc[included.year.eq(year)]
            add(facts, f"year_{year}_qualifying_population_rows_before_outcome_missing_exclusion", len(year_population))
            for group in ["SUV-only", "sedan-only"]:
                group_rows = year_population.loc[year_population.comparison_group.eq(group)]
                add(facts, f"year_{year}_{group}_population_rows_before_outcome_missing_exclusion", len(group_rows))
                add(facts, f"year_{year}_{group}_rows_missing_{outcome}", int(group_rows[outcome].isna().sum()))
                add(facts, f"year_{year}_{group}_usable_denominator_rows_after_missing_outcome_exclusion", int(group_rows[outcome].notna().sum()))
            add(facts, f"year_{year}_rows_with_both_types_excluded", int((valid_dates.year.eq(year) & valid_dates.comparison_group.eq("both_types")).sum()))
            add(facts, f"year_{year}_rows_with_neither_clear_type_excluded", int((valid_dates.year.eq(year) & valid_dates.comparison_group.eq("outside_comparison")).sum()))

        for col in VEHICLE_COLUMNS:
            add(facts, f"{col}_rows_missing_or_unknown_among_valid_dates_before_vehicle_filter", int(valid_dates[col + "_missing"].sum()))
            add(facts, f"{col}_rows_at_unknown_or_default_marker_among_valid_dates_before_vehicle_filter", int(valid_dates[col + "_default"].sum()))
            add(facts, f"{col}_impossible_label_check", "not assessable: free-text vehicle labels have no supplied allowed-value list")

        add(facts, "comparison_group_missing_rows_in_qualifying_population", int(included.comparison_group.isna().sum()))
        add(facts, "comparison_group_default_concentration", "not applicable: derived two-level group, with both-types and outside-comparison rows excluded")
        add(facts, f"{outcome}_missing_rows_in_qualifying_population", int(included[outcome].isna().sum()))
        add(facts, "qualifying_population_rows_before_missing_outcome_exclusion", len(included))
        add(facts, "SUV-only_qualifying_rows_before_missing_outcome_exclusion", int(included.comparison_group.eq("SUV-only").sum()))
        add(facts, "sedan-only_qualifying_rows_before_missing_outcome_exclusion", int(included.comparison_group.eq("sedan-only").sum()))
        add(facts, "rows_with_both_types_excluded_in_plan_years", int(valid_dates.comparison_group.eq("both_types").sum()))
        add(facts, "rows_with_neither_clear_type_excluded_in_plan_years", int(valid_dates.comparison_group.eq("outside_comparison").sum()))
        add(facts, "vehicle_type_classification", "SUV if any code contains SUV or SPORT UTILITY; sedan if any contains SEDAN; both present excluded; all other/unknown/ambiguous-only crashes excluded")
        add(facts, "plan_years", "2016-2025 inclusive; ten complete calendar years")
        add(facts, "outcome_values_or_sums", "not computed in data check")
        pd.DataFrame(facts).to_csv(OUT / f"check_{option_id}.csv", index=False)


if __name__ == "__main__":
    main()
