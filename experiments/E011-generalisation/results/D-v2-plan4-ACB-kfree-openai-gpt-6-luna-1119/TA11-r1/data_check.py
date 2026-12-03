from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"

conn = duckdb.connect()
df = conn.execute(
    """
    SELECT crash_date, borough,
           number_of_persons_injured, number_of_persons_killed
    FROM read_parquet(?)
    WHERE crash_date IS NOT NULL
    """,
    [str(DATA)],
).df()
df["crash_date"] = pd.to_datetime(df["crash_date"])
df["year"] = df["crash_date"].dt.year

canonical = {"BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND"}
sentinels = {"UNKNOWN", "UNSPECIFIED", "N/A", "NA", "NONE", "NULL", "NOT REPORTED"}


def borough_status(value):
    if pd.isna(value):
        return "null"
    normalized = " ".join(str(value).strip().upper().split())
    if not normalized:
        return "empty string"
    if normalized in sentinels:
        return "unknown/default sentinel"
    if normalized not in canonical:
        return "nonstandard/impossible borough"
    return "valid borough"


df["borough_status"] = df["borough"].map(borough_status)
df["borough_normalized"] = df["borough"].map(
    lambda value: " ".join(str(value).strip().upper().split()) if pd.notna(value) else None
)

selected_years = list(range(2013, 2026))
plan_specs = {
    1: {"population": "2013–2025 crash rows with both person injury and death counts present", "outcomes": ["number_of_persons_injured", "number_of_persons_killed"]},
    2: {"population": "2013–2025 crash rows with person death count present", "outcomes": ["number_of_persons_killed"]},
    3: {"population": "2013–2025 crash rows with both person injury and death counts present", "outcomes": ["number_of_persons_injured", "number_of_persons_killed"]},
}

all_years = sorted(df["year"].unique())
coverage = {}
for year in all_years:
    dates = df.loc[df["year"] == year, "crash_date"]
    first, last = dates.min().date(), dates.max().date()
    full = first.month == 1 and first.day == 1 and last.month == 12 and last.day == 31
    coverage[year] = (first, last, full)

for plan_id, spec in plan_specs.items():
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": value})

    add("selected_years", ", ".join(map(str, selected_years)))
    add("years_in_file_and_coverage", "; ".join(f"{year}: {coverage[year][0]} through {coverage[year][1]} ({'complete' if coverage[year][2] else 'partial'})" for year in all_years))
    add("final_population_definition", spec["population"])
    in_years = df["year"].isin(selected_years)
    population_mask = in_years & df[spec["outcomes"]].notna().all(axis=1)
    pop = df.loc[population_mask]
    add("rows_selected_years_before_outcome_filter", int(in_years.sum()))
    add("population_rows_selected_years", len(pop))
    add("rows_in_excluded_partial_years", int(df["year"].isin([year for year in all_years if not coverage[year][2]]).sum()))

    for year in selected_years:
        year_mask = df["year"] == year
        pop_year = pop.loc[pop["year"] == year]
        add(f"population_rows_{year}", len(pop_year))

    # Fields that define row eligibility are checked before eligibility filtering.
    for column in spec["outcomes"]:
        missing = int(df.loc[in_years, column].isna().sum())
        add(f"missing_{column}_before_filter_selected_years", missing)
        for year in selected_years:
            add(f"missing_{column}_before_filter_{year}", int(df.loc[df["year"] == year, column].isna().sum()))

    # Borough is checked on the rows that constitute the plan population.
    statuses = pop["borough_status"]
    for status in ["null", "empty string", "unknown/default sentinel", "nonstandard/impossible borough"]:
        add(f"borough_{status.replace('/', '_').replace(' ', '_')}_rows_in_population", int(statuses.eq(status).sum()))
    add("borough_missing_or_nonstandard_rows_in_population", int((statuses != "valid borough").sum()))
    nonstandard_values = sorted(
        str(value) for value in pop.loc[pop["borough_status"] == "nonstandard/impossible borough", "borough_normalized"].dropna().unique()
    )
    add("borough_nonstandard_distinct_values_in_population", ", ".join(nonstandard_values) if nonstandard_values else "none")
    add("rows_excluded_for_missing_outcome_fields_selected_years", int((in_years & ~df[spec["outcomes"]].notna().all(axis=1)).sum()))
    for year in selected_years:
        add(f"rows_excluded_for_missing_outcome_fields_{year}", int(((df["year"] == year) & ~df[spec["outcomes"]].notna().all(axis=1)).sum()))

    pd.DataFrame(facts).to_csv(OUT / f"check_{plan_id}.csv", index=False)
