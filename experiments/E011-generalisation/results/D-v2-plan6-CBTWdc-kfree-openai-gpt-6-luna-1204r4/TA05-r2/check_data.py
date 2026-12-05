import csv
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
SELECTED = ["crash_date", "number_of_persons_injured", *VEHICLE_COLUMNS]
MISSING_WORDS = {
    "", "unknown", "unk", "unspecified", "not reported", "n/a", "na",
    "null", "none", "-", "0",
}


def code_status(value):
    if pd.isna(value):
        return "missing"
    text = str(value).strip()
    if text.lower() in MISSING_WORDS:
        return "missing"
    return text


def code_group(value):
    text = code_status(value)
    if text == "missing":
        return None
    normalized = text.upper()
    if "SUV" in normalized or "SPORT UTILITY" in normalized:
        return "SUV-involved"
    if "SEDAN" in normalized or normalized == "PASSENGER VEHICLE":
        return "regular-car-involved"
    return None


def main():
    columns = ", ".join(f'"{column}"' for column in SELECTED)
    df = duckdb.connect().execute(
        f"SELECT {columns} FROM read_parquet(?)", [str(ROOT / "data" / "crashes.parquet")]
    ).fetchdf()
    df["crash_date"] = pd.to_datetime(df["crash_date"], errors="coerce")
    df["year"] = df["crash_date"].dt.year
    dated = df[df["year"].notna()].copy()
    dated["year"] = dated["year"].astype(int)
    for column in VEHICLE_COLUMNS:
        df[column + "_status"] = df[column].map(code_status)
        df[column + "_group"] = df[column].map(code_group)
    df["injury_observed"] = df["number_of_persons_injured"].notna()
    df["SUV-involved"] = df[[c + "_group" for c in VEHICLE_COLUMNS]].eq("SUV-involved").any(axis=1)
    df["regular-car-involved"] = df[[c + "_group" for c in VEHICLE_COLUMNS]].eq("regular-car-involved").any(axis=1)
    dated = df[df["year"].notna()].copy()
    dated["year"] = dated["year"].astype(int)

    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    add("rows_total", len(df))
    add("crash_date_missing_or_unparseable_rows", int(df["year"].isna().sum()))
    if len(dated):
        add("year_range", f"{dated['year'].min()}-{dated['year'].max()}")
    years = sorted(dated["year"].unique().tolist())
    for year in years:
        year_rows = dated[dated["year"] == year]
        dates = year_rows["crash_date"]
        is_partial = dates.min().month != 1 or dates.min().day != 1 or dates.max().month != 12 or dates.max().day != 31
        add(f"year_{year}_rows_all_dated", len(year_rows))
        add(f"year_{year}_coverage", f"{dates.min().date()} through {dates.max().date()}; {'partial' if is_partial else 'full calendar year'}")
        add(f"year_{year}_number_of_persons_injured_missing_rows", int(year_rows["number_of_persons_injured"].isna().sum()))
        usable = year_rows[year_rows["number_of_persons_injured"].notna()]
        for group in ("SUV-involved", "regular-car-involved"):
            add(f"year_{year}_{group}_rows_usable", int(usable[group].sum()))
        add(f"year_{year}_both_groups_rows_usable", int((usable["SUV-involved"] & usable["regular-car-involved"]).sum()))
        add(f"year_{year}_unique_population_rows_usable", int((usable["SUV-involved"] | usable["regular-car-involved"]).sum()))
        add(f"year_{year}_rows_without_matching_group_usable", int((~usable["SUV-involved"] & ~usable["regular-car-involved"]).sum()))

    add("number_of_persons_injured_missing_rows_all_dates", int(df["number_of_persons_injured"].isna().sum()))
    usable_all = dated[dated["number_of_persons_injured"].notna()]
    add("SUV-involved_rows_usable_all_years", int(usable_all["SUV-involved"].sum()))
    add("regular-car-involved_rows_usable_all_years", int(usable_all["regular-car-involved"].sum()))
    add("both_groups_rows_usable_all_years", int((usable_all["SUV-involved"] & usable_all["regular-car-involved"]).sum()))
    add("unique_population_rows_usable_all_years", int((usable_all["SUV-involved"] | usable_all["regular-car-involved"]).sum()))
    add("rows_without_matching_group_usable_all_years", int((~usable_all["SUV-involved"] & ~usable_all["regular-car-involved"]).sum()))
    population = usable_all[usable_all["SUV-involved"] | usable_all["regular-car-involved"]]
    for column in VEHICLE_COLUMNS:
        missing = df[column + "_status"].eq("missing")
        add(f"{column}_missing_or_default_rows_all_dates", int(missing.sum()))
        population_values = population[column + "_status"]
        population_missing = population_values.eq("missing")
        add(f"{column}_missing_or_default_rows_usable_population", int(population_missing.sum()))
        for year in years:
            yr_mask = dated["year"].eq(year)
            vals = dated.loc[yr_mask, column + "_status"]
            missing_count = int(vals.eq("missing").sum())
            add(f"year_{year}_{column}_missing_or_default_rows", missing_count)
            add(f"year_{year}_{column}_missing_or_default_share", f"{missing_count / max(len(vals), 1):.6f}")
            # List observed category values that the planned predicates select.
            selected_values = {}
            for value in vals[vals.ne("missing")].unique():
                if code_group(value) is not None:
                    selected_values[str(value)] = int(vals.eq(value).sum())
            add(f"year_{year}_{column}_selected_values_count", selected_values)
            pop_year_values = population.loc[population["year"].eq(year), column + "_status"]
            pop_selected_values = {}
            for value in pop_year_values[pop_year_values.ne("missing")].unique():
                if code_group(value) is not None:
                    pop_selected_values[str(value)] = int(pop_year_values.eq(value).sum())
            add(f"year_{year}_{column}_population_missing_or_default_rows", int(pop_year_values.eq("missing").sum()))
            add(f"year_{year}_{column}_population_selected_values_count", pop_selected_values)

    # Check the implemented crash-level grouping on the final usable population.
    for year in years:
        yr = dated[dated["year"] == year]
        usable = yr[yr["number_of_persons_injured"].notna()]
        add(f"year_{year}_usable_rows_after_any_group", int((usable["SUV-involved"] | usable["regular-car-involved"]).sum()))

    for framing_id in (1, 2):
        with (OUT / f"check_{framing_id}.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=["fact", "value"])
            writer.writeheader()
            writer.writerows(facts)


if __name__ == "__main__":
    main()
