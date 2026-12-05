import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"


def check(plan_id: int) -> None:
    plan_path = OUT / f"plan_{plan_id}.json"
    plan = json.loads(plan_path.read_text())
    initial = plan["initial_plan"]
    outcome = initial["columns_to_check"][1]
    con = duckdb.connect()
    data_path = str(DATA).replace("'", "''")
    con.execute(f"CREATE VIEW crashes AS SELECT crash_date, {outcome} FROM read_parquet('{data_path}')")

    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    # Missing dates cannot be assigned to a planned year; record their count separately.
    null_dates = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
    add("rows with missing crash_date (unassignable to a plan year)", null_dates)
    add("crash_date representation", "DATE type: empty strings, unknown words, and impossible calendar dates cannot be stored as values")
    add("crash_date default-value check", "the supplied schema defines no default date value; NULL dates are counted separately and only 2014-2025 dates are used")

    by_year = con.execute(
        """
        SELECT year(crash_date) AS yr, count(*) AS n,
               min(crash_date) AS first_observed_date,
               max(crash_date) AS last_observed_date,
               count(*) FILTER (WHERE outcome IS NULL) AS missing_outcome
        FROM crashes
        WHERE crash_date >= DATE '2014-01-01' AND crash_date < DATE '2026-01-01'
        GROUP BY yr ORDER BY yr
        """.replace("outcome", outcome)
    ).fetchall()
    total_rows = sum(row[1] for row in by_year)
    total_missing = sum(row[4] for row in by_year)
    add("rows with usable crash_date in plan years (before outcome-missing exclusion)", total_rows)
    add(f"rows missing {outcome} in plan years", total_missing)

    by_year_dict = {row[0]: row for row in by_year}
    for year in range(2014, 2026):
        row = by_year_dict.get(year)
        if row:
            _, n, first_date, last_date, missing = row
            add(f"{year} rows with usable crash_date (before outcome-missing exclusion)", n)
            add(f"{year} rows missing {outcome}", missing)
            add(f"{year} observed crash_date range", f"{first_date} to {last_date}")
            # Report boundary coverage from observed date values, not from outcomes.
            start = f"{year}-01-01"
            end = f"{year}-12-31"
            partial = first_date.isoformat() != start or last_date.isoformat() != end
            add(f"{year} observed date coverage at calendar boundaries", "partial/does not reach both endpoints" if partial else "reaches both endpoints")
            add(f"{year} rows retained after excluding missing {outcome}", n - missing)
        else:
            add(f"{year} rows with usable crash_date (before outcome-missing exclusion)", 0)
            add(f"{year} rows missing {outcome}", 0)
            add(f"{year} observed crash_date range", "no rows")
            add(f"{year} observed date coverage at calendar boundaries", "no observations; year coverage absent")
            add(f"{year} rows retained after excluding missing {outcome}", 0)

    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(facts)
    con.close()


if __name__ == "__main__":
    check(1)
    check(2)
