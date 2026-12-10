import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DB = duckdb.connect()
parquet_path = str(ROOT / "data/crashes.parquet").replace("'", "''")
DB.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{parquet_path}')")

date_info = DB.execute(
    """
    SELECT MIN(crash_date), MAX(crash_date), COUNT(*) FILTER (WHERE crash_date IS NULL),
           COUNT(*) FILTER (WHERE crash_date IN (DATE '1900-01-01', DATE '1970-01-01', DATE '0001-01-01'))
    FROM crashes
    """
).fetchone()
years = [r[0] for r in DB.execute(
    "SELECT DISTINCT YEAR(crash_date) FROM crashes WHERE crash_date IS NOT NULL ORDER BY 1"
).fetchall()]
if not years:
    raise ValueError("No nonmissing crash_date years found")
min_year, max_year = min(years), max(years)

for option_id in (1, 2):
    facts = []

    def add(fact, value):
        facts.append((fact, str(value)))

    add("plan_years", ", ".join(map(str, years)))
    add("all_rows_in_plan_years", DB.execute(
        "SELECT COUNT(*) FROM crashes WHERE crash_date >= ? AND crash_date < ?",
        [f"{min_year}-01-01", f"{max_year + 1}-01-01"],
    ).fetchone()[0])
    add("crash_date_missing_all_file", date_info[2])
    add("crash_date_default_sentinel_all_file", date_info[3])
    add("crash_date_file_minimum", date_info[0])
    add("crash_date_file_maximum", date_info[1])

    for year in years:
        rows = DB.execute(
            """
            SELECT COUNT(*) AS all_year_rows,
                   COUNT(*) FILTER (WHERE MONTH(crash_date) BETWEEN 1 AND 6) AS first_half_rows,
                   MIN(crash_date) AS first_date, MAX(crash_date) AS last_date,
                   MIN(crash_date) FILTER (WHERE MONTH(crash_date) BETWEEN 1 AND 6) AS first_half_first_date,
                   MAX(crash_date) FILTER (WHERE MONTH(crash_date) BETWEEN 1 AND 6) AS first_half_last_date,
                   COUNT(DISTINCT MONTH(crash_date)) FILTER (WHERE MONTH(crash_date) BETWEEN 1 AND 6) AS first_half_months,
                   COUNT(*) FILTER (WHERE MONTH(crash_date) BETWEEN 1 AND 6
                                      AND number_of_persons_killed IS NULL) AS first_half_killed_missing,
                   COUNT(*) FILTER (WHERE number_of_persons_killed IS NULL) AS year_killed_missing,
                   COUNT(*) FILTER (WHERE number_of_persons_killed < 0) AS year_killed_impossible,
                   COUNT(*) FILTER (WHERE MONTH(crash_date) BETWEEN 1 AND 6
                                      AND number_of_persons_killed < 0) AS first_half_killed_impossible
            FROM crashes WHERE YEAR(crash_date) = ?
            """,
            [year],
        ).fetchone()
        all_year, first_half, first_date, last_date, half_first_date, half_last_date, months, h_missing, y_missing, y_impossible, h_impossible = rows
        add(f"year_{year}_all_rows", all_year)
        add(f"year_{year}_first_half_rows_before_outcome_filter", first_half)
        add(f"year_{year}_crash_date_first", first_date)
        add(f"year_{year}_crash_date_last", last_date)
        add(f"year_{year}_first_half_first_observed_date", half_first_date)
        add(f"year_{year}_first_half_last_observed_date", half_last_date)
        add(f"year_{year}_observed_first_half_months", months)
        add(f"year_{year}_number_of_persons_killed_missing_before_outcome_filter", y_missing)
        add(f"year_{year}_number_of_persons_killed_impossible_negative_before_outcome_filter", y_impossible)
        add(f"year_{year}_first_half_number_of_persons_killed_missing", h_missing)
        add(f"year_{year}_first_half_number_of_persons_killed_impossible_negative", h_impossible)
        retained = first_half - h_missing - h_impossible
        add(f"year_{year}_first_half_rows_retained_by_final_filter", retained)
        partial = first_date is None or first_date.isoformat() > f"{year}-01-01" or last_date.isoformat() < f"{year}-12-31"
        add(f"year_{year}_calendar_year_has_partial_observed_date_span", partial)
        first_half_boundary_gap = half_first_date is None or half_first_date.isoformat() > f"{year}-01-01" or half_last_date.isoformat() < f"{year}-06-30"
        add(f"year_{year}_first_half_boundary_not_observed_completeness_unknown", first_half_boundary_gap)

    with (OUT / f"check_{option_id}.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
