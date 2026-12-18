import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]


def check(plan_id):
    con = duckdb.connect()
    con.execute("SET threads=4")
    file_sql = "read_parquet(?)"
    # This check deliberately reads only the planned date and factor columns.
    df = con.execute(
        f"SELECT crash_date, {', '.join(FACTORS)} FROM {file_sql}", [str(DATA)]
    ).fetchdf()
    df["crash_date"] = __import__("pandas").to_datetime(df["crash_date"], errors="coerce")
    df["year"] = df["crash_date"].dt.year
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": value})

    n_rows = len(df)
    add("population_rows_all_years", n_rows)
    add("crash_date_missing_rows", int(df["crash_date"].isna().sum()))
    years = sorted(int(y) for y in df["year"].dropna().unique())
    year_rows = []
    for year in years:
        subset = df[df["year"] == year]
        first = subset["crash_date"].min().date().isoformat()
        last = subset["crash_date"].max().date().isoformat()
        complete = first == f"{year}-01-01" and last == f"{year}-12-31"
        year_rows.append({"year": year, "rows": len(subset), "first_date": first, "last_date": last, "complete_calendar_year_by_bounds": complete})
        add(f"rows_year_{year}", len(subset))
        add(f"year_{year}_first_date", first)
        add(f"year_{year}_last_date", last)
        add(f"year_{year}_complete_calendar_year_by_bounds", str(complete).lower())

    # Boundary years lacking Jan 1 or Dec 31 are treated as partial and excluded.
    complete_years = [y["year"] for y in year_rows if y["complete_calendar_year_by_bounds"]]
    partial_years = [y["year"] for y in year_rows if not y["complete_calendar_year_by_bounds"]]
    complete_row_counts = {y["year"]: y["rows"] for y in year_rows if y["complete_calendar_year_by_bounds"]}
    adjacent_changes = [
        (abs(complete_row_counts[y] - complete_row_counts[y - 1]), y - 1, y,
         complete_row_counts[y - 1], complete_row_counts[y])
        for y in complete_years if y - 1 in complete_row_counts
    ]
    largest_change = max(adjacent_changes)
    add(
        "largest_adjacent_complete_year_row_change",
        f"{largest_change[1]} to {largest_change[2]}: "
        f"{largest_change[4] - largest_change[3]:+d} rows "
        f"({largest_change[3]} to {largest_change[4]})",
    )

    # Factor diagnostics are evaluated on complete-year rows before numerator selection.
    planned_years = set(complete_years)
    plan_df = df[df["year"].isin(planned_years)].copy()
    add("planned_population_rows_complete_years", len(plan_df))
    # Numeric strings are not contributing-factor labels in this categorical field.
    missing_tokens = {"", "unknown", "unspecified", "n/a", "na", "not available", "not known", "null", "1", "80"}
    for col in FACTORS:
        vals = plan_df[col]
        normalized = vals.astype("string").str.strip().str.lower()
        missing = vals.isna() | normalized.isin(missing_tokens)
        add(f"{col}_missing_or_unknown_rows", int(missing.sum()))
        add(f"{col}_null_or_blank_rows", int((vals.isna() | normalized.eq("")).sum()))
        add(f"{col}_unspecified_rows", int(normalized.eq("unspecified").sum()))
        add(f"{col}_numeric_code_1_or_80_rows", int(normalized.isin({"1", "80"}).sum()))

    all_missing = plan_df[FACTORS].apply(
        lambda col: col.isna() | col.astype("string").str.strip().str.lower().isin(missing_tokens)
    ).all(axis=1)
    add("rows_all_five_factor_fields_missing_or_unknown", int(all_missing.sum()))

    add("complete_years_included", ",".join(map(str, complete_years)))
    add("partial_years_excluded", ",".join(map(str, partial_years)))
    for plan_id_local in (1, 2):
        with (OUT / f"check_{plan_id_local}.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["fact", "value"])
            writer.writeheader()
            writer.writerows(facts)
    con.close()


if __name__ == "__main__":
    check(1)
