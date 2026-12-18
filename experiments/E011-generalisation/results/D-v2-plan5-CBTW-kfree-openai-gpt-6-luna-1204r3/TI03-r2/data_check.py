import csv
from pathlib import Path

import duckdb


DATA = "data/crashes.parquet"
OUT = Path("out")
YEARS = range(2013, 2026)


def run_check(option_id, with_outcome_columns=False):
    connection = duckdb.connect()
    outcome_select = """
        , count(*) FILTER (WHERE number_of_persons_injured IS NULL) AS missing_injured
        , count(*) FILTER (WHERE number_of_persons_killed IS NULL) AS missing_killed
        , count(*) FILTER (WHERE number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL) AS missing_either
        , count(*) FILTER (WHERE number_of_persons_injured IS NOT NULL AND number_of_persons_killed IS NOT NULL) AS complete_outcomes
        , count(*) FILTER (WHERE number_of_persons_injured < 0) AS impossible_injured
        , count(*) FILTER (WHERE number_of_persons_killed < 0) AS impossible_killed
    """ if with_outcome_columns else ""
    result = connection.execute(
        f"""
        SELECT year(crash_date) AS yr, count(*) AS rows_in_year,
               min(crash_date) AS first_date, max(crash_date) AS last_date
        {outcome_select}
        FROM read_parquet(?)
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
        GROUP BY yr
        ORDER BY yr
        """,
        [DATA],
    ).fetchall()

    null_dates = connection.execute(
        "SELECT count(*) FROM read_parquet(?) WHERE crash_date IS NULL", [DATA]
    ).fetchone()[0]
    bounds = connection.execute(
        """
        SELECT min(crash_date), max(crash_date)
        FROM read_parquet(?)
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
        """,
        [DATA],
    ).fetchone()

    facts = []

    def add(fact, value):
        facts.append((fact, str(value)))

    per_year = {int(row[0]): row for row in result}
    total_rows = sum(row[1] for row in result)
    add("rows_in_2013_2025_date_range", total_rows)
    add("crash_date_null_rows_in_file_dropped_by_year_filter", null_dates)
    add("earliest_crash_date_in_plan_years", bounds[0])
    add("latest_crash_date_in_plan_years", bounds[1])
    for year in YEARS:
        row = per_year.get(year)
        count = 0 if row is None else row[1]
        add(f"rows_in_year_{year}", count)
        add(f"first_crash_date_in_year_{year}", "none" if row is None else row[2])
        add(f"last_crash_date_in_year_{year}", "none" if row is None else row[3])
        add(f"crash_date_missing_share_in_year_{year}", "0 (DATE is non-null for rows grouped into this year)")
        add(f"crash_date_values_grouped_in_year_{year}", count)
        if with_outcome_columns:
            missing_injured = 0 if row is None else row[4]
            missing_killed = 0 if row is None else row[5]
            missing_either = 0 if row is None else row[6]
            complete_outcomes = 0 if row is None else row[7]
            impossible_injured = 0 if row is None else row[8]
            impossible_killed = 0 if row is None else row[9]
            add(f"number_of_persons_injured_missing_rows_in_year_{year}", missing_injured)
            add(f"number_of_persons_killed_missing_rows_in_year_{year}", missing_killed)
            add(f"number_of_persons_injured_missing_share_in_year_{year}", missing_injured / count if count else 0)
            add(f"number_of_persons_killed_missing_share_in_year_{year}", missing_killed / count if count else 0)
            add(f"rows_missing_either_outcome_in_year_{year}", missing_either)
            add(f"rows_passing_known_outcome_filter_in_year_{year}", complete_outcomes)
            add(f"negative_number_of_persons_injured_rows_in_year_{year}", impossible_injured)
            add(f"negative_number_of_persons_killed_rows_in_year_{year}", impossible_killed)
    add("part_year_assessment", f"range in plan years is {bounds[0]} through {bounds[1]}; compare against per-year counts")
    if with_outcome_columns:
        add("population_rows_before_missing_outcome_filter", total_rows)
        add("number_of_persons_injured_missing_rows_total", sum(row[4] for row in result))
        add("number_of_persons_killed_missing_rows_total", sum(row[5] for row in result))
        add("rows_missing_either_outcome_total", sum(row[6] for row in result))
        add("rows_passing_known_outcome_filter_total", sum(row[7] for row in result))
        add("negative_number_of_persons_injured_rows_total", sum(row[8] for row in result))
        add("negative_number_of_persons_killed_rows_total", sum(row[9] for row in result))

    with (OUT / f"check_{option_id}.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
    connection.close()


run_check(1)
run_check(2, with_outcome_columns=True)
