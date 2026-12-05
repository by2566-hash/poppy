from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent
EXPECTED_BOROUGHS = {"BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND"}
UNKNOWN_BOROUGH = {"UNKNOWN", "UNSPECIFIED", "N/A", "NA", "NONE", "NULL", "NOT REPORTED"}


def main():
    con = duckdb.connect()
    file = str(DATA).replace("'", "''")
    # Date coverage determines whether boundary calendar years are partial.
    coverage = con.execute(
        f"SELECT MIN(crash_date), MAX(crash_date), COUNT(*) FILTER (WHERE crash_date IS NULL) FROM read_parquet('{file}')"
    ).fetchone()
    first_date, last_date, missing_dates = coverage
    if first_date is None:
        raise ValueError("No crash dates are available")
    first_year, last_year = first_date.year, last_date.year
    complete_years = list(range(first_year, last_year + 1))
    partial_years = []
    if first_date.month != 1 or first_date.day != 1:
        partial_years.append(first_year)
        complete_years.remove(first_year)
    if last_date.month != 12 or last_date.day != 31:
        if last_year not in partial_years:
            partial_years.append(last_year)
        if last_year in complete_years:
            complete_years.remove(last_year)
    years_sql = ",".join(str(y) for y in complete_years)
    if not complete_years:
        raise ValueError("No complete calendar years are represented")

    for option_id in (1, 2, 3, 4):
        outcome_col = "number_of_motorist_injured" if option_id in (1, 2) else "number_of_motorist_killed"
        facts = []

        def add(fact, value):
            facts.append({"fact": fact, "value": value})

        add("file_first_crash_date (coverage check)", first_date.isoformat())
        add("file_last_crash_date (coverage check)", last_date.isoformat())
        add("partial_calendar_years_excluded", ", ".join(map(str, partial_years)) or "none")
        add("complete_calendar_years_in_plan", ", ".join(map(str, complete_years)))
        add("crash_date_missing_or_unassignable_to_a_year", int(missing_dates))

        annual = con.execute(
            f"""
            SELECT year(crash_date) AS year, COUNT(*) AS rows_in_year,
                   COUNT(*) FILTER (WHERE borough IS NULL OR trim(borough) = '') AS borough_null_or_blank,
                   COUNT(*) FILTER (
                       WHERE borough IS NOT NULL AND trim(borough) <> ''
                         AND upper(trim(borough)) IN ({','.join(repr(x) for x in sorted(UNKNOWN_BOROUGH))})
                   ) AS borough_unknown_word,
                   COUNT(*) FILTER (
                       WHERE borough IS NOT NULL AND trim(borough) <> ''
                         AND upper(trim(borough)) NOT IN ({','.join(repr(x) for x in sorted(EXPECTED_BOROUGHS | UNKNOWN_BOROUGH))})
                   ) AS borough_impossible_or_unrecognized
            FROM read_parquet('{file}')
            WHERE year(crash_date) IN ({years_sql})
            GROUP BY year(crash_date)
            ORDER BY year
            """
        ).fetchdf()

        target_annual = con.execute(
            f"""
            SELECT year(crash_date) AS year, COUNT(*) AS target_population_rows,
                   COUNT(*) FILTER (WHERE borough IS NULL OR trim(borough) = '') AS borough_missing_in_population,
                   COUNT(*) FILTER (WHERE {outcome_col} IS NULL) AS outcome_missing
            FROM read_parquet('{file}')
            WHERE year(crash_date) IN ({years_sql})
              AND upper(trim(borough)) IN ('BRONX', 'MANHATTAN')
            GROUP BY year(crash_date)
            ORDER BY year
            """
        ).fetchdf()

        borough_annual = con.execute(
            f"""
            SELECT year(crash_date) AS year, upper(trim(borough)) AS borough, COUNT(*) AS rows
            FROM read_parquet('{file}')
            WHERE year(crash_date) IN ({years_sql})
              AND upper(trim(borough)) IN ('BRONX', 'MANHATTAN')
            GROUP BY year(crash_date), upper(trim(borough))
            ORDER BY year, borough
            """
        ).fetchdf()

        annual = annual.merge(target_annual, on="year", how="left").fillna(0)
        annual_rows = int(annual["rows_in_year"].sum())
        target_rows = int(annual["target_population_rows"].sum())
        add("rows_in_complete_years_before_borough_filter", annual_rows)
        add("rows_in_final_population_across_complete_years", target_rows)
        null_blank_boroughs = int(annual["borough_null_or_blank"].sum())
        unknown_boroughs = int(annual["borough_unknown_word"].sum())
        unrecognized_boroughs = int(annual["borough_impossible_or_unrecognized"].sum())
        add("borough_null_or_blank_before_filter_total", null_blank_boroughs)
        add("borough_null_or_blank_before_filter_share_of_complete_year_rows", f"{null_blank_boroughs / annual_rows:.6%}")
        add("borough_unknown_word_before_filter_total", unknown_boroughs)
        add("borough_impossible_or_unrecognized_before_filter_total", unrecognized_boroughs)
        for row in annual.itertuples(index=False):
            y = int(row.year)
            add(f"{y}_rows_in_complete_year_before_borough_filter", int(row.rows_in_year))
            add(f"{y}_rows_in_final_population", int(row.target_population_rows))
            add(f"{y}_borough_null_or_blank_before_filter", int(row.borough_null_or_blank))
            add(f"{y}_borough_unknown_word_before_filter", int(row.borough_unknown_word))
            add(f"{y}_borough_impossible_or_unrecognized_before_filter", int(row.borough_impossible_or_unrecognized))
            add(f"{y}_borough_missing_in_final_population", int(row.borough_missing_in_population))
            add(f"{y}_{outcome_col}_missing_in_final_population", int(row.outcome_missing))
        for row in borough_annual.itertuples(index=False):
            add(f"{int(row.year)}_{row.borough}_rows_in_final_population", int(row.rows))
        add(
            f"{outcome_col}_missing_in_final_population_total",
            int(annual["outcome_missing"].sum()),
        )
        add("borough_group_missing_in_final_population_total", int(annual["borough_missing_in_population"].sum()))

        if len(annual) > 1:
            changes = [
                (abs(int(annual.iloc[i + 1]["target_population_rows"]) - int(annual.iloc[i]["target_population_rows"])),
                 int(annual.iloc[i]["year"]), int(annual.iloc[i + 1]["year"]))
                for i in range(len(annual) - 1)
            ]
            magnitude, earlier, later = max(changes)
            signed_change = int(
                annual.loc[annual.year == later, "target_population_rows"].iloc[0]
                - annual.loc[annual.year == earlier, "target_population_rows"].iloc[0]
            )
            add("largest_adjacent_year_change_in_final_population_rows", f"{earlier} to {later}: {signed_change:+d} rows (absolute {magnitude})")
        borough_changes = []
        for borough, group in borough_annual.groupby("borough"):
            group = group.sort_values("year").reset_index(drop=True)
            for i in range(len(group) - 1):
                before, after = int(group.iloc[i]["rows"]), int(group.iloc[i + 1]["rows"])
                borough_changes.append((abs(after - before), borough, int(group.iloc[i]["year"]), int(group.iloc[i + 1]["year"]), after - before))
        magnitude, borough, earlier, later, signed_change = max(borough_changes)
        add(
            "largest_adjacent_year_change_in_borough_year_denominator",
            f"{borough}, {earlier} to {later}: {signed_change:+d} rows (absolute {magnitude})",
        )

        pd.DataFrame(facts).to_csv(OUT / f"check_{option_id}.csv", index=False)
    con.close()


if __name__ == "__main__":
    main()
