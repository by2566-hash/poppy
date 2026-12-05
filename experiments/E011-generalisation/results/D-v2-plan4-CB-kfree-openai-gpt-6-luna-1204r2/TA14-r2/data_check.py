import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
VEHICLE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN_TEXT = {
    "", "UNKNOWN", "UNKN", "UNSPECIFIED", "NOT SPECIFIED", "NOT REPORTED",
    "N/A", "NA", "N.A.", "NONE", "NULL", "MISSING", "UNK",
}


def normalized(series):
    return series.astype("string").str.strip().str.upper()


def unknown_mask(series):
    values = normalized(series)
    return series.isna() | values.isin(UNKNOWN_TEXT)


def truck_mask(frame):
    result = pd.Series(False, index=frame.index)
    for col in VEHICLE_COLS:
        values = normalized(frame[col]).fillna("")
        result |= values.str.contains("TRUCK", regex=False) | values.str.startswith("LARGE COM VEH")
    return result


def population_for(frame, plan_id):
    killed = pd.to_numeric(frame["number_of_persons_killed"], errors="coerce")
    fatal = killed.gt(0).fillna(False)
    truck = truck_mask(frame)
    if plan_id == 1:
        return truck & fatal
    if plan_id == 2:
        return fatal
    # For the truck-crash fatality share, retain only rows with a usable death
    # count in the final denominator; missing values must not be treated as nonfatal.
    return truck & killed.notna() & killed.ge(0)


def add(rows, fact, value):
    rows.append({"fact": fact, "value": str(value)})


def main():
    frame = duckdb.connect().execute(
        "SELECT crash_date, number_of_persons_killed, "
        + ", ".join(VEHICLE_COLS)
        + f" FROM read_parquet('{DATA.as_posix()}')"
    ).df()
    frame["crash_date"] = pd.to_datetime(frame["crash_date"], errors="coerce")
    frame["year"] = frame["crash_date"].dt.year
    years = sorted(int(year) for year in frame["year"].dropna().unique())
    date_rows = frame.loc[frame["year"].notna()].copy()
    date_rows["year"] = date_rows["year"].astype(int)

    dates_by_year = {}
    full_years = []
    partial_years = []
    for year, group in date_rows.groupby("year"):
        min_date = group["crash_date"].min().date().isoformat()
        max_date = group["crash_date"].max().date().isoformat()
        full = min_date == f"{year}-01-01" and max_date == f"{year}-12-31"
        dates_by_year[int(year)] = (min_date, max_date, full)
        (full_years if full else partial_years).append(int(year))

    for plan_id in (1, 2, 3):
        rows = []
        pop = population_for(date_rows, plan_id)
        truck = truck_mask(date_rows)
        fatal = pd.to_numeric(date_rows["number_of_persons_killed"], errors="coerce").gt(0).fillna(False)
        add(rows, "file_years", ", ".join(map(str, years)))
        add(rows, "complete_years_by_observed_date_bounds", ", ".join(map(str, full_years)) or "none")
        add(rows, "partial_years_by_observed_date_bounds", ", ".join(map(str, partial_years)) or "none")
        add(rows, "final_comparison_years_complete_by_observed_date_bounds", ", ".join(map(str, full_years)) or "none")
        add(rows, "crash_date_rows_without_assignable_year_in_file", int(frame["crash_date"].isna().sum()))
        for year in years:
            group = date_rows.loc[date_rows["year"].eq(year)]
            group_pop = pop.loc[group.index]
            min_date, max_date, full = dates_by_year[year]
            add(rows, f"year_{year}_date_bounds_and_completeness", f"{min_date} to {max_date}; {'complete by bounds' if full else 'partial by bounds'}")
            add(rows, f"year_{year}_rows_in_plan_population", int(group_pop.sum()))
        pop_counts = [(year, int(pop.loc[date_rows["year"].eq(year)].sum())) for year in years]
        for (year_a, count_a), (year_b, count_b) in zip(pop_counts, pop_counts[1:]):
            if year_b == year_a + 1:
                add(rows, f"adjacent_population_row_change_{year_a}_to_{year_b}", count_b - count_a)

        # Filter-column checks are made before that filter is applied; group-column
        # checks are made on the plan's population. Fatality is a filter in plans 1-2.
        killed_scope = date_rows if plan_id in (1, 2) else date_rows.loc[truck]
        add(rows, "number_of_persons_killed_missing_or_unparseable_rows_in_check_scope", int(pd.to_numeric(killed_scope["number_of_persons_killed"], errors="coerce").isna().sum()))
        killed_numeric = pd.to_numeric(killed_scope["number_of_persons_killed"], errors="coerce")
        add(rows, "number_of_persons_killed_impossible_negative_rows_in_check_scope", int(killed_numeric.lt(0).sum()))

        code_scope = date_rows if plan_id in (1, 3) else date_rows.loc[pop]
        for col in VEHICLE_COLS:
            missing = unknown_mask(code_scope[col])
            add(rows, f"{col}_missing_blank_unknown_rows_in_check_scope", int(missing.sum()))
            # Vehicle codes are text categories; the normalized placeholder set is
            # the only default/unknown pile-up designated by this plan.
            add(rows, f"{col}_default_or_unknown_placeholder_rows_in_check_scope", int(missing.sum()))

        # A crash is classifiable as having no truck code when at least one code is
        # usable; all-five-unknown rows remain unclassified in plan 2.
        if plan_id == 2:
            all_codes_unknown = pd.Series(True, index=code_scope.index)
            for col in VEHICLE_COLS:
                all_codes_unknown &= unknown_mask(code_scope[col])
            add(rows, "fatal_population_rows_with_all_five_vehicle_codes_missing_or_unknown", int(all_codes_unknown.sum()))
        if plan_id == 1:
            fatal_scope = date_rows.loc[fatal]
            all_codes_unknown = pd.Series(True, index=fatal_scope.index)
            for col in VEHICLE_COLS:
                all_codes_unknown &= unknown_mask(fatal_scope[col])
            add(rows, "fatal_candidate_rows_with_all_five_vehicle_codes_missing_or_unknown", int(all_codes_unknown.sum()))
        if plan_id == 3:
            all_codes_unknown = pd.Series(True, index=date_rows.index)
            for col in VEHICLE_COLS:
                all_codes_unknown &= unknown_mask(date_rows[col])
            add(rows, "all_crash_rows_with_all_five_vehicle_codes_missing_or_unknown", int(all_codes_unknown.sum()))
            final_year_mask = date_rows["year"].isin(full_years)
            truck_rows = date_rows.loc[final_year_mask & truck]
            truck_killed = pd.to_numeric(truck_rows["number_of_persons_killed"], errors="coerce")
            add(rows, "truck_candidate_rows_with_missing_or_unparseable_death_count_in_final_years", int(truck_killed.isna().sum()))

        # Repeat the data-quality counts on the complete-year window selected for
        # final comparison, so decisions and disclosures describe plotted years.
        final_rows = date_rows.loc[date_rows["year"].isin(full_years)]
        final_fatal = pd.to_numeric(final_rows["number_of_persons_killed"], errors="coerce").gt(0).fillna(False)
        final_truck = truck_mask(final_rows)
        final_killed_scope = final_rows if plan_id in (1, 2) else final_rows.loc[final_truck]
        add(rows, "final_period_number_of_persons_killed_missing_or_unparseable_rows_before_filter", int(pd.to_numeric(final_killed_scope["number_of_persons_killed"], errors="coerce").isna().sum()))
        final_code_scope = final_rows if plan_id in (1, 3) else final_rows.loc[final_fatal]
        for col in VEHICLE_COLS:
            add(rows, f"final_period_{col}_missing_blank_unknown_rows_in_check_scope", int(unknown_mask(final_code_scope[col]).sum()))
        final_all_unknown = pd.Series(True, index=final_code_scope.index)
        for col in VEHICLE_COLS:
            final_all_unknown &= unknown_mask(final_code_scope[col])
        add(rows, "final_period_check_scope_rows_with_all_five_vehicle_codes_missing_or_unknown", int(final_all_unknown.sum()))
        if plan_id == 1:
            final_fatal_rows = final_rows.loc[final_fatal]
            fatal_all_unknown = pd.Series(True, index=final_fatal_rows.index)
            for col in VEHICLE_COLS:
                fatal_all_unknown &= unknown_mask(final_fatal_rows[col])
            add(rows, "final_period_fatal_candidate_rows_with_all_five_vehicle_codes_missing_or_unknown", int(fatal_all_unknown.sum()))

        pd.DataFrame(rows, columns=["fact", "value"]).to_csv(OUT / f"check_{plan_id}.csv", index=False)


if __name__ == "__main__":
    main()
