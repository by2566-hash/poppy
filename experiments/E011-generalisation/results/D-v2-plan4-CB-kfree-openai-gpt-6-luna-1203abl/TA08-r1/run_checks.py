import calendar
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
path = str(DATA).replace("'", "''")
con = duckdb.connect()
con.execute(f"CREATE VIEW crash_dates AS SELECT crash_date FROM read_parquet('{path}')")
year_rows = con.execute(
    """
    SELECT year(crash_date)::INTEGER AS year,
           count(*)::BIGINT AS dated_rows,
           min(crash_date) AS first_date,
           max(crash_date) AS last_date,
           count(DISTINCT crash_date)::BIGINT AS distinct_crash_dates
    FROM crash_dates
    WHERE crash_date IS NOT NULL
    GROUP BY year
    ORDER BY year
    """
).df()
total_rows = con.execute("SELECT count(*)::BIGINT FROM crash_dates").fetchone()[0]
date_missing = con.execute("SELECT count(*)::BIGINT FROM crash_dates WHERE crash_date IS NULL").fetchone()[0]
default_dates = con.execute(
    "SELECT count(*)::BIGINT FROM crash_dates WHERE crash_date IN (DATE '1900-01-01', DATE '1970-01-01', DATE '0001-01-01')"
).fetchone()[0]
dated_year_sum = int(year_rows["dated_rows"].sum())
complete_year_rows = int(year_rows.loc[year_rows["year"].between(2013, 2025), "dated_rows"].sum())

for framing_id in (1, 2, 3):
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    outcomes = None
    if framing_id in (2, 3):
        selected = """
            count(*) FILTER (WHERE number_of_persons_injured IS NULL)::BIGINT AS injured_missing,
            count(*) FILTER (WHERE number_of_persons_killed IS NULL)::BIGINT AS killed_missing,
            count(*) FILTER (WHERE number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL)::BIGINT AS missing_either,
            count(*) FILTER (WHERE number_of_persons_injured IS NULL AND number_of_persons_killed IS NULL)::BIGINT AS missing_both
        """
        if framing_id == 3:
            selected += ", count(*) FILTER (WHERE number_of_persons_injured = 0)::BIGINT AS injured_zero, count(*) FILTER (WHERE number_of_persons_killed = 0)::BIGINT AS killed_zero"
        outcomes = con.execute(
            f"""
            SELECT year(crash_date)::INTEGER AS year, {selected}
            FROM read_parquet('{path}')
            WHERE crash_date IS NOT NULL
            GROUP BY year ORDER BY year
            """
        ).df().set_index("year")

    add("file_rows_total", total_rows)
    add("rows_with_missing_crash_date (unassignable to year/season)", date_missing)
    add("rows_with_common_default_crash_date (1900-01-01, 1970-01-01, 0001-01-01)", default_dates)
    add("rows_with_usable_crash_date_and_year", dated_year_sum)
    add("plan_years_2013_2025_rows_before_outcome_filter", complete_year_rows)
    for row in year_rows.itertuples(index=False):
        year = int(row.year)
        last_day = calendar.monthrange(year, 12)[1]
        first_date = str(row.first_date)[:10]
        last_date_value = str(row.last_date)[:10]
        complete = first_date == f"{year:04d}-01-01" and last_date_value == f"{year:04d}-12-{last_day:02d}"
        add(f"year_{year}_rows_with_assignable_date", int(row.dated_rows))
        add(f"year_{year}_date_range_and_boundary_coverage", f"{first_date} to {last_date_value}; boundary_complete={str(complete).lower()}; distinct_dates={int(row.distinct_crash_dates)}")
        if framing_id in (2, 3):
            outcome = outcomes.loc[year]
            add(f"year_{year}_number_of_persons_injured_missing_rows", int(outcome.injured_missing))
            add(f"year_{year}_number_of_persons_killed_missing_rows", int(outcome.killed_missing))
            add(f"year_{year}_rows_missing_either_person_outcome", int(outcome.missing_either))
            add(f"year_{year}_rows_after_complete_case_outcome_filter", int(row.dated_rows - outcome.missing_either))
        if framing_id == 3:
            add(f"year_{year}_number_of_persons_injured_zero_default_rows", int(outcome.injured_zero))
            add(f"year_{year}_number_of_persons_killed_zero_default_rows", int(outcome.killed_zero))

    if framing_id in (2, 3):
        add("all_dated_years_number_of_persons_injured_missing_rows", int(outcomes["injured_missing"].sum()))
        add("all_dated_years_number_of_persons_killed_missing_rows", int(outcomes["killed_missing"].sum()))
        complete = con.execute(
            f"""
            SELECT count(*)::BIGINT AS rows,
                   count(*) FILTER (WHERE number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL)::BIGINT AS missing_either,
                   count(*) FILTER (WHERE number_of_persons_injured IS NULL AND number_of_persons_killed IS NULL)::BIGINT AS missing_both
            FROM read_parquet('{path}')
            WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
            """
        ).fetchone()
        add("complete_years_2013_2025_rows_before_outcome_missing_filter", int(complete[0]))
        add("complete_years_2013_2025_rows_missing_either_person_outcome", int(complete[1]))
        add("complete_years_2013_2025_rows_missing_both_person_outcomes", int(complete[2]))
        add("complete_years_2013_2025_rows_after_complete_case_outcome_filter", int(complete[0] - complete[1]))
    if framing_id == 3:
        add("all_dated_years_number_of_persons_injured_zero_default_rows", int(outcomes["injured_zero"].sum()))
        add("all_dated_years_number_of_persons_killed_zero_default_rows", int(outcomes["killed_zero"].sum()))

    pd.DataFrame(facts).to_csv(OUT / f"check_{framing_id}.csv", index=False)
