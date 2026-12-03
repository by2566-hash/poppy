from datetime import date
from pathlib import Path

import duckdb
import pandas as pd


OUT = Path("out")
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = {
    "", "unknown", "unk", "unspecified", "not specified", "not reported",
    "not provided", "not known", "n/a", "na", "none", "null", "missing",
    "no data", "undetermined",
}

frame = duckdb.sql(
    "SELECT crash_date, " + ", ".join(VEHICLE_COLUMNS) +
    " FROM read_parquet('data/crashes.parquet')"
).df()
frame["crash_date"] = pd.to_datetime(frame["crash_date"])
frame["year"] = frame["crash_date"].dt.year


def recorded(value):
    if pd.isna(value):
        return False
    return str(value).strip().casefold() not in UNKNOWN


for plan_id in (1, 2):
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": value})

    years = sorted(frame["year"].dropna().unique().astype(int).tolist())
    add("file_years", f"{years[0]}-{years[-1]} ({len(years)} calendar years)")
    add("all_crash_rows_in_plan_years", int(len(frame)))
    eligible = frame[VEHICLE_COLUMNS].apply(lambda col: col.map(recorded)).sum(axis=1).ge(1)
    if plan_id == 1:
        population = pd.Series(True, index=frame.index)
        population_label = "all crash rows"
    else:
        population = eligible
        population_label = "rows with at least one recorded vehicle type"
        add("rows_dropped_by_any_vehicle_type_filter", int((~eligible).sum()))
        add("share_rows_dropped_by_any_vehicle_type_filter", f"{(~eligible).mean():.6%}")
    add("plan_population", population_label)
    add("plan_population_rows", int(population.sum()))

    for year in years:
        year_mask = frame["year"].eq(year)
        first_day, last_day = date(year, 1, 1), date(year, 12, 31)
        observed_min = frame.loc[year_mask, "crash_date"].min().date()
        observed_max = frame.loc[year_mask, "crash_date"].max().date()
        is_partial = observed_min > first_day or observed_max < last_day
        year_population = year_mask & population
        add(f"rows_{year}_in_plan_population", int(year_population.sum()))
        add(f"{year}_coverage", f"{observed_min} through {observed_max}; {'partial' if is_partial else 'full'} calendar year")

    for column in VEHICLE_COLUMNS:
        # For plan 2 these diagnostics intentionally precede the eligibility filter.
        # For plan 1, the population is every row in each year.
        nonrecorded = ~frame[column].map(recorded)
        add(f"{column}_missing_unknown_blank_rows", int(nonrecorded.sum()))
        add(f"{column}_missing_unknown_blank_share", f"{nonrecorded.mean():.6%}")
        normalized = frame[column].map(
            lambda x: str(x).strip().casefold() if pd.notna(x) else "<null>"
        )
        default_tokens = normalized.isin(UNKNOWN - {""})
        add(f"{column}_placeholder_default_rows", int(default_tokens.sum()))
        counts = frame.loc[~nonrecorded, column].astype(str).str.strip().value_counts()
        if len(counts):
            add(f"{column}_most_common_recorded_value", f"{counts.index[0]} ({int(counts.iloc[0])} rows)")
        else:
            add(f"{column}_most_common_recorded_value", "none")

    # Follow-up checks for the final, complete-year range adopted after the
    # first coverage check. These are the rows used by both final plans.
    final_period = frame["year"].between(2013, 2025)
    final_frame = frame.loc[final_period]
    final_eligible = final_frame[VEHICLE_COLUMNS].apply(lambda col: col.map(recorded)).sum(axis=1).ge(1)
    add("final_plan_years", "2013-2025 inclusive (full calendar years)")
    add("final_plan_all_rows_2013_2025", int(len(final_frame)))
    add("final_plan_eligible_rows_2013_2025", int(final_eligible.sum()))
    add("final_plan_rows_dropped_no_vehicle_type_2013_2025", int((~final_eligible).sum()))
    add("final_plan_share_dropped_no_vehicle_type_2013_2025", f"{(~final_eligible).mean():.6%}")
    for year in range(2013, 2026):
        year_mask = final_frame["year"].eq(year)
        add(f"final_plan_all_rows_{year}", int(year_mask.sum()))
        add(f"final_plan_eligible_rows_{year}", int((year_mask & final_eligible).sum()))
        add(f"final_plan_rows_dropped_no_vehicle_type_{year}", int((year_mask & ~final_eligible).sum()))
    for column in VEHICLE_COLUMNS:
        missing = ~final_frame[column].map(recorded)
        add(f"final_period_{column}_missing_unknown_blank_rows", int(missing.sum()))
        add(f"final_period_{column}_missing_unknown_blank_share", f"{missing.mean():.6%}")
        normalized_final = final_frame[column].map(
            lambda x: str(x).strip().casefold() if pd.notna(x) else "<null>"
        )
        default_tokens_final = normalized_final.isin(UNKNOWN - {""})
        add(f"final_period_{column}_placeholder_default_rows", int(default_tokens_final.sum()))

    add(
        "impossible_vehicle_value_audit",
        "No vehicle-type codebook is supplied; nonblank, non-placeholder free-text values cannot be reliably classified as impossible and are retained as recorded.",
    )
    pd.DataFrame(facts).to_csv(OUT / f"check_{plan_id}.csv", index=False)
