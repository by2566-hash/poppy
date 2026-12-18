import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
OUTCOMES = ["number_of_persons_injured", "number_of_persons_killed"]

con = duckdb.connect()
parquet_path = str(ROOT / "data/crashes.parquet").replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{parquet_path}')")

for option_id in (1, 2, 3):
    plan = json.loads((OUT / f"plan_{option_id}.json").read_text())["initial_plan"]
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    null_dates = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
    default_dates = con.execute(
        "SELECT count(*) FROM crashes WHERE crash_date IN (DATE '1900-01-01', DATE '1970-01-01', DATE '0001-01-01')"
    ).fetchone()[0]
    invalid_dates = con.execute(
        "SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND (year(crash_date) < 1900 OR year(crash_date) > 2026)"
    ).fetchone()[0]
    date_range = con.execute(
        "SELECT min(crash_date), max(crash_date) FROM crashes WHERE crash_date IS NOT NULL AND year(crash_date) BETWEEN 1900 AND 2026"
    ).fetchone()
    add("rows with missing crash_date (excluded because year/season cannot be assigned)", null_dates)
    add("rows with default crash_date values 1900-01-01, 1970-01-01, or 0001-01-01", default_dates)
    add("rows with crash_date year outside 1900-2026 (invalid date for this analysis)", invalid_dates)
    add("usable crash_date range", f"{date_range[0]} to {date_range[1]}")

    # With a date-usable population, determine observed year bounds and row counts.
    by_year = con.execute(
        """SELECT year(crash_date) AS yr, count(*) AS row_count,
                  min(crash_date) AS first_date, max(crash_date) AS last_date,
                  min(month(crash_date)) AS first_month, max(month(crash_date)) AS last_month
           FROM crashes
           WHERE crash_date IS NOT NULL AND year(crash_date) BETWEEN 1900 AND 2026
           GROUP BY yr ORDER BY yr"""
    ).fetchall()
    add("number of observed usable years", len(by_year))
    for yr, count, first_date, last_date, first_month, last_month in by_year:
        partial = first_month > 1 or last_month < 12
        add(
            f"year {yr}: usable crash rows; observed date range; boundary coverage",
            f"{count}; {first_date} to {last_date}; first month={first_month}, last month={last_month}; "
            f"{'partial boundary year' if partial else 'Jan-Dec boundary months observed'}",
        )

    # The final seasonal comparison uses only complete Jan-Dec years, as identified
    # from boundary-month coverage; outcome missingness is checked before dropping it.
    partial_years = [row[0] for row in by_year if row[4] > 1 or row[5] < 12]
    complete_years = [row[0] for row in by_year if row[0] not in partial_years]
    add("partial boundary years identified and excluded", ", ".join(map(str, partial_years)) or "none")
    add("complete calendar years retained", f"{min(complete_years)}-{max(complete_years)}" if complete_years else "none")
    complete_year_sql = f"year(crash_date) BETWEEN {min(complete_years)} AND {max(complete_years)}"
    add(
        "rows in complete-year population before outcome-missing exclusion",
        con.execute(f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND {complete_year_sql}").fetchone()[0],
    )
    checked_outcomes = OUTCOMES if option_id in (1, 2) else ["number_of_persons_killed"]
    for outcome in checked_outcomes:
        missing = con.execute(
            f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND {complete_year_sql} AND {outcome} IS NULL"
        ).fetchone()[0]
        add(f"{outcome}: rows missing in complete-year population before exclusion (missingness only)", missing)
    if option_id in (1, 2):
        missing_filter = "number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL"
        missing_label = "rows missing either summed outcome in complete-year population; excluded from final population"
        final_filter = "number_of_persons_injured IS NOT NULL AND number_of_persons_killed IS NOT NULL"
    else:
        missing_filter = "number_of_persons_killed IS NULL"
        missing_label = "rows missing number_of_persons_killed in complete-year population; excluded from final population"
        final_filter = "number_of_persons_killed IS NOT NULL"
    missing_rows = con.execute(
        f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND {complete_year_sql} AND ({missing_filter})"
    ).fetchone()[0]
    add(missing_label, missing_rows)
    for yr in complete_years:
        pre = con.execute(
            f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND year(crash_date) = {yr}"
        ).fetchone()[0]
        final = con.execute(
            f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND year(crash_date) = {yr} "
            f"AND {final_filter}"
        ).fetchone()[0]
        add(f"year {yr}: complete-year population rows before outcome-missing exclusion", pre)
        add(f"year {yr}: final population rows after outcome-missing exclusion", final)

    check_path = OUT / f"check_{option_id}.csv"
    with check_path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(facts)
