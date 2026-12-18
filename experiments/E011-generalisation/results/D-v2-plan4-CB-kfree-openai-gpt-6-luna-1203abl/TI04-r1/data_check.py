import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = (ROOT / "data" / "crashes.parquet").as_posix()
START_YEAR = 2010
END_YEAR = 2025
FINAL_START_YEAR = 2013


def facts_for_plan():
    con = duckdb.connect()
    quoted_data = DATA.replace("'", "''")
    con.execute(
        "CREATE VIEW crashes AS SELECT crash_date, number_of_persons_killed "
        f"FROM read_parquet('{quoted_data}')"
    )
    facts = []

    def add(fact, value):
        facts.append((fact, str(value)))

    # The filter column is checked before its date-range filter so NULL dates
    # that the annual analysis cannot assign to a year are visible.
    add("source_rows_with_missing_crash_date", con.execute(
        "SELECT count(*) FROM crashes WHERE crash_date IS NULL"
    ).fetchone()[0])
    add("source_rows_with_nonfinite_crash_date", con.execute(
        "SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND NOT isfinite(crash_date)"
    ).fetchone()[0])

    sentinel_dates = ["1900-01-01", "1970-01-01", "2000-01-01"]
    for sentinel in sentinel_dates:
        n = con.execute(
            "SELECT count(*) FROM crashes WHERE crash_date = CAST(? AS DATE) "
            "AND crash_date >= DATE '2010-01-01' AND crash_date < DATE '2026-01-01'",
            [sentinel],
        ).fetchone()[0]
        add(f"planned_year_rows_at_date_default_{sentinel}", n)

    rows = con.execute(
        "SELECT year(crash_date) AS year, count(*) AS crash_rows, "
        "count(*) FILTER (WHERE number_of_persons_killed IS NULL) AS missing_killed_rows, "
        "count(*) FILTER (WHERE number_of_persons_killed IS NOT NULL) AS eligible_rows, "
        "min(crash_date) AS first_date, max(crash_date) AS last_date "
        "FROM crashes WHERE crash_date >= DATE '2010-01-01' AND crash_date < DATE '2026-01-01' "
        "GROUP BY year ORDER BY year"
    ).fetchall()
    year_facts = {row[0]: row for row in rows}
    add("planned_date_range_crash_rows", sum(row[1] for row in rows))
    add("planned_date_range_rows_missing_number_of_persons_killed", sum(row[2] for row in rows))
    add("planned_date_range_rows_with_recorded_number_of_persons_killed", sum(row[3] for row in rows))
    final_rows = [row for row in rows if FINAL_START_YEAR <= row[0] <= END_YEAR]
    final_crashes = sum(row[1] for row in final_rows)
    final_missing = sum(row[2] for row in final_rows)
    final_eligible = sum(row[3] for row in final_rows)
    add("final_plan_2013_2025_crash_rows_before_outcome_filter", final_crashes)
    add("final_plan_2013_2025_rows_missing_number_of_persons_killed", final_missing)
    add("final_plan_2013_2025_rows_with_recorded_number_of_persons_killed", final_eligible)
    add(
        "final_plan_2013_2025_share_rows_missing_number_of_persons_killed_percent",
        f"{100 * final_missing / final_crashes:.6f}" if final_crashes else "not applicable",
    )

    for year in range(START_YEAR, END_YEAR + 1):
        row = year_facts.get(year)
        if row:
            _, crash_rows, missing_killed, eligible_rows, first_date, last_date = row
        else:
            crash_rows, missing_killed, eligible_rows, first_date, last_date = 0, 0, 0, "none", "none"
        add(f"{year}_crash_rows_before_outcome_filter", crash_rows)
        add(f"{year}_rows_missing_number_of_persons_killed", missing_killed)
        add(f"{year}_eligible_rows_after_outcome_filter", eligible_rows)
        add(f"{year}_first_crash_date", first_date)
        add(f"{year}_last_crash_date", last_date)
        if crash_rows and (str(first_date) != f"{year}-01-01" or str(last_date) != f"{year}-12-31"):
            add(f"{year}_partial_year_coverage", f"yes; observed {first_date} through {last_date}")
        else:
            add(f"{year}_partial_year_coverage", "no observed edge-date gap" if crash_rows else "no rows")

    for plan_id in (1, 2):
        path = OUT / f"check_{plan_id}.csv"
        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["fact", "value"])
            writer.writerows(facts)
    con.close()


if __name__ == "__main__":
    facts_for_plan()
