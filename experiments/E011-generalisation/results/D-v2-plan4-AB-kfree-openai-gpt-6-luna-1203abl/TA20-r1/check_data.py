import json
from pathlib import Path

import duckdb
import pandas as pd


OUT = Path("out")
DATA = "data/crashes.parquet"
UNKNOWN_STREET_VALUES = {
    "UNKNOWN",
    "UNKNOWABLE",
    "UNSPECIFIED",
    "NOT SPECIFIED",
    "NOT REPORTED",
    "NOT PROVIDED",
    "N/A",
    "NA",
    "NONE",
    "NULL",
}
FINAL_YEARS = set(range(2013, 2026))


def add(facts, fact, value):
    facts.append({"fact": fact, "value": str(value)})


con = duckdb.connect()
for option_id, outcome_columns in {
    1: [],
    2: ["number_of_persons_injured", "number_of_persons_killed"],
    3: ["number_of_persons_killed"],
}.items():
    columns = ["borough", "crash_date", "on_street_name", *outcome_columns]
    selected = ", ".join(f'"{column}"' for column in columns)
    df = con.execute(f'SELECT {selected} FROM read_parquet(?)', [DATA]).fetchdf()
    facts = []

    borough = df["borough"].astype("string").str.strip().str.upper()
    manhattan = borough.eq("MANHATTAN").fillna(False)
    base = df.loc[manhattan].copy()
    dates = pd.to_datetime(base["crash_date"], errors="coerce")
    valid_date = dates.notna()
    base["_year"] = dates.dt.year
    base["_date"] = dates

    street = base["on_street_name"].astype("string").str.strip()
    street_upper = street.str.upper()
    street_missing = (
        street.isna()
        | street.eq("").fillna(False)
        | street_upper.isin(UNKNOWN_STREET_VALUES).fillna(False)
    )
    base["_street_missing"] = street_missing
    base["_street_group"] = street_upper

    add(facts, "manhattan_rows_total", len(base))
    add(facts, "manhattan_rows_missing_crash_date", int((~valid_date).sum()))
    add(facts, "manhattan_rows_with_valid_crash_date", int(valid_date.sum()))
    add(facts, "borough_missing_or_unknown_in_used_manhattan_rows", 0)
    add(facts, "borough_default_value_in_used_rows", "MANHATTAN (selection criterion; not a missing/default category)")
    add(facts, "crash_date_missing_or_impossible_in_manhattan_rows", int((~valid_date).sum()))
    add(facts, "on_street_name_missing_any_form_in_manhattan_rows", int(street_missing.sum()))
    add(facts, "on_street_name_missing_share_in_manhattan_rows", f"{street_missing.mean():.8f}" if len(base) else "NA")
    null_street = street.isna()
    blank_street = street.eq("").fillna(False)
    placeholder_street = street_upper.isin(UNKNOWN_STREET_VALUES).fillna(False)
    add(facts, "on_street_name_null_rows", int(null_street.sum()))
    add(facts, "on_street_name_blank_rows", int(blank_street.sum()))
    add(facts, "on_street_name_unknown_placeholder_rows", int(placeholder_street.sum()))

    valid_base = base.loc[valid_date].copy()
    valid_base["_street_missing"] = street_missing.loc[valid_date].to_numpy()
    candidate = valid_base.loc[~valid_base["_street_missing"]].copy()
    final_year_base = valid_base.loc[valid_base["_year"].isin(FINAL_YEARS)].copy()
    final_year_candidate = candidate.loc[candidate["_year"].isin(FINAL_YEARS)].copy()
    add(facts, "rows_with_valid_date_and_named_street_before_outcome_filter", len(candidate))
    add(facts, "valid_date_rows_excluded_for_missing_or_unknown_street", int(valid_base["_street_missing"].sum()))
    add(
        facts,
        "street_missing_share_of_valid_date_manhattan_rows",
        f"{valid_base['_street_missing'].mean():.8f}" if len(valid_base) else "NA",
    )
    add(facts, "final_plan_years", "2013-2025 (complete calendar years only)")
    add(facts, "final_years_manhattan_valid_date_rows", len(final_year_base))
    add(facts, "final_years_rows_excluded_for_missing_or_unknown_street", int(final_year_base["_street_missing"].sum()))
    add(
        facts,
        "final_years_street_missing_share_of_manhattan_rows",
        f"{final_year_base['_street_missing'].mean():.8f}" if len(final_year_base) else "NA",
    )
    add(facts, "final_years_named_street_rows_before_outcome_filter", len(final_year_candidate))
    add(facts, "partial_year_named_street_rows_excluded_from_final_plan", int((~candidate["_year"].isin(FINAL_YEARS)).sum()))
    add(facts, "partial_year_manhattan_rows_excluded_from_final_plan", int((~valid_base["_year"].isin(FINAL_YEARS)).sum()))

    if len(valid_date):
        first_date = dates.loc[valid_date].min()
        last_date = dates.loc[valid_date].max()
        add(facts, "first_valid_manhattan_crash_date", first_date.date().isoformat())
        add(facts, "last_valid_manhattan_crash_date", last_date.date().isoformat())
    else:
        first_date = last_date = None

    for year, year_rows in valid_base.groupby("_year", sort=True):
        year_candidate = year_rows.loc[~year_rows["_street_missing"]]
        year_dates = year_rows["_date"]
        year_min, year_max = year_dates.min(), year_dates.max()
        partial = year_min.month != 1 or year_min.day != 1 or year_max.month != 12 or year_max.day != 31
        prefix = f"year_{int(year)}"
        add(facts, f"{prefix}_manhattan_valid_date_rows", len(year_rows))
        add(facts, f"{prefix}_named_street_rows_before_outcome_filter", len(year_candidate))
        add(facts, f"{prefix}_excluded_missing_or_unknown_street_rows", int(year_rows["_street_missing"].sum()))
        add(facts, f"{prefix}_observed_date_min", year_min.date().isoformat())
        add(facts, f"{prefix}_observed_date_max", year_max.date().isoformat())
        add(facts, f"{prefix}_partial_year", str(bool(partial)).lower())

        if outcome_columns:
            outcome_missing = pd.Series(False, index=year_candidate.index)
            for column in outcome_columns:
                missing = year_candidate[column].isna()
                add(facts, f"{prefix}_{column}_missing_rows_in_named_street_candidates", int(missing.sum()))
                outcome_missing |= missing
            add(facts, f"{prefix}_rows_excluded_for_any_missing_summed_outcome", int(outcome_missing.sum()))
            add(facts, f"{prefix}_rows_with_all_required_outcomes_present", int((~outcome_missing).sum()))

    for column in outcome_columns:
        missing = candidate[column].isna()
        add(facts, f"{column}_missing_rows_in_named_street_candidates", int(missing.sum()))
        add(
            facts,
            f"{column}_missing_share_in_named_street_candidates",
            f"{missing.mean():.8f}" if len(candidate) else "NA",
        )
        final_missing = final_year_candidate[column].isna()
        add(facts, f"final_years_{column}_missing_rows_in_named_street_candidates", int(final_missing.sum()))
        add(
            facts,
            f"final_years_{column}_missing_share_in_named_street_candidates",
            f"{final_missing.mean():.8f}" if len(final_year_candidate) else "NA",
        )

    if option_id == 1:
        plan_rows = final_year_candidate
    elif option_id == 2:
        plan_rows = final_year_candidate.dropna(subset=outcome_columns)
    else:
        plan_rows = final_year_candidate.dropna(subset=outcome_columns)
    add(facts, "final_plan_population_rows_across_valid_years", len(plan_rows))
    for year, year_rows in plan_rows.groupby("_year", sort=True):
        add(facts, f"year_{int(year)}_final_plan_population_rows", len(year_rows))

    pd.DataFrame(facts).to_csv(OUT / f"check_{option_id}.csv", index=False)

con.close()
