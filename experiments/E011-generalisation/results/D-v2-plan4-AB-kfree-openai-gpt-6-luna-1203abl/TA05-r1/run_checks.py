import duckdb
import pandas as pd


SOURCE = "./data/crashes.parquet"
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
OUTCOME_COLS = ["number_of_persons_injured", "number_of_persons_killed"]
PLACEHOLDERS = {
    "",
    "unknown",
    "unk",
    "unspecified",
    "not known",
    "not provided",
    "n/a",
    "na",
    "none",
    "null",
}


def type_masks(frame):
    values = frame[TYPE_COLS].fillna("").apply(lambda col: col.astype(str).str.strip().str.lower())
    suv = values.apply(
        lambda col: col.str.contains(r"\bsuv\b|sport utility", regex=True, na=False)
    ).any(axis=1)
    car = values.apply(
        lambda col: col.str.contains(
            r"sedan|coupe|hatchback|passenger vehicle|passenger car", regex=True, na=False
        )
    ).any(axis=1)
    return suv, car, values


def run(plan_id):
    con = duckdb.connect()
    df = con.execute(
        f"""SELECT crash_date, {', '.join(TYPE_COLS)}, {', '.join(OUTCOME_COLS)}
            FROM read_parquet('{SOURCE}')"""
    ).df()
    df["crash_date"] = pd.to_datetime(df["crash_date"], errors="coerce")
    date_missing = int(df["crash_date"].isna().sum())
    df = df[df["crash_date"].notna()].copy()
    df["year"] = df["crash_date"].dt.year
    suv, car, type_values = type_masks(df)
    df["suv_listed"] = suv
    df["car_listed"] = car
    df["either_listed"] = suv | car

    rows = []

    def fact(name, value):
        rows.append({"fact": name, "value": str(value)})

    fact("valid_date_crash_rows_all_years", len(df))
    fact("crash_date_missing_or_unusable_rows_excluded", date_missing)
    fact("crash_date_impossible_values", "0 detectable beyond missing/unusable; source column is DATE-typed")
    fact("plan_population_rows_any_target_type_all_years", int(df["either_listed"].sum()))
    fact("rows_suv_listed_all_years", int(suv.sum()))
    fact("rows_regular_car_listed_all_years", int(car.sum()))
    fact("rows_listed_in_both_categories_all_years", int((suv & car).sum()))
    for year, g in df.groupby("year", sort=True):
        fact(f"valid_date_crash_rows_year_{year}", len(g))
        fact(f"plan_population_rows_any_target_type_year_{year}", int(g["either_listed"].sum()))
        fact(f"rows_suv_listed_year_{year}", int(g["suv_listed"].sum()))
        fact(f"rows_regular_car_listed_year_{year}", int(g["car_listed"].sum()))
        fact(f"rows_listed_in_both_categories_year_{year}", int((g["suv_listed"] & g["car_listed"]).sum()))

    for col in TYPE_COLS:
        vals = type_values[col]
        in_population = df["either_listed"]
        fact(
            f"{col}_missing_any_form_rows_in_plan_population",
            int((in_population & (vals.isin(PLACEHOLDERS))).sum()),
        )
        fact(
            f"{col}_default_unknown_or_unspecified_rows_in_plan_population",
            int((in_population & vals.isin(PLACEHOLDERS - {""})).sum()),
        )
        fact(
            f"{col}_impossible_values_assessment",
            "not assessable: VARCHAR column has no supplied controlled vocabulary",
        )

    final = df[df["year"].between(2013, 2025)].copy()
    final_suv, final_car, final_type_values = type_masks(final)
    final_either = final_suv | final_car
    fact("final_plan_complete_years", "2013-2025 inclusive")
    fact("final_plan_source_rows_valid_date", len(final))
    fact("final_plan_rows_with_either_target_type", int(final_either.sum()))
    fact("final_plan_rows_with_neither_target_type_excluded", int((~final_either).sum()))
    fact(
        "final_plan_rows_with_neither_target_type_excluded_share_of_valid_date_rows",
        f"{(~final_either).sum() / len(final):.6%}",
    )
    fact("final_plan_rows_suv_listed", int(final_suv.sum()))
    fact("final_plan_rows_regular_car_listed", int(final_car.sum()))
    fact("final_plan_rows_in_both_categories", int((final_suv & final_car).sum()))

    for col in TYPE_COLS:
        vals = final_type_values[col]
        fact(
            f"final_{col}_missing_any_form_rows_in_plan_population",
            int((final_either & vals.isin(PLACEHOLDERS)).sum()),
        )
        fact(
            f"final_{col}_default_unknown_or_unspecified_rows_in_plan_population",
            int((final_either & vals.isin(PLACEHOLDERS - {""})).sum()),
        )
        fact(
            f"final_{col}_impossible_values_assessment",
            "not assessable: VARCHAR column has no supplied controlled vocabulary",
        )

    for col in OUTCOME_COLS:
        fact(
            f"{col}_missing_rows_in_plan_population",
            int((df["either_listed"] & df[col].isna()).sum()),
        )
        fact(
            f"final_{col}_missing_rows_in_plan_population",
            int((final_either & final[col].isna()).sum()),
        )

    fact(
        "final_plan_rows_missing_either_outcome_field",
        int((final_either & (final[OUTCOME_COLS].isna().any(axis=1))).sum()),
    )

    for year in sorted(df["year"].unique()):
        g = df[(df["year"] == year) & df["either_listed"]]
        for col in OUTCOME_COLS:
            fact(f"{col}_missing_rows_year_{year}_in_plan_population", int(g[col].isna().sum()))

    minimum = df["crash_date"].min().date()
    maximum = df["crash_date"].max().date()
    for year in sorted(df["year"].unique()):
        year_start = pd.Timestamp(year=int(year), month=1, day=1).date()
        year_end = pd.Timestamp(year=int(year), month=12, day=31).date()
        observed_start = df.loc[df["year"] == year, "crash_date"].min().date()
        observed_end = df.loc[df["year"] == year, "crash_date"].max().date()
        if observed_start != year_start or observed_end != year_end:
            fact(
                f"partial_year_{year}",
                f"yes; observed date range {observed_start} through {observed_end}; calendar range {year_start} through {year_end}",
            )
    fact("overall_observed_date_range", f"{minimum} through {maximum}")

    pd.DataFrame(rows).to_csv(f"./out/check_{plan_id}.csv", index=False)


if __name__ == "__main__":
    run(1)
    run(2)
