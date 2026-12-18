import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
con = duckdb.connect()

plans = {
    1: {"years": list(range(2014, 2026))},
    2: {"years": [2013, 2025]},
    3: {"years": list(range(2014, 2026))},
}

for plan_id, spec in plans.items():
    years = spec["years"]
    years_sql = ", ".join(str(y) for y in years)
    rows = con.execute(
        f"""
        SELECT COUNT(*) FILTER (
                   WHERE EXTRACT(YEAR FROM crash_date) IN ({years_sql})
               ) AS n,
               MIN(crash_date) FILTER (
                   WHERE EXTRACT(YEAR FROM crash_date) IN ({years_sql})
               ) AS first_date,
               MAX(crash_date) FILTER (
                   WHERE EXTRACT(YEAR FROM crash_date) IN ({years_sql})
               ) AS last_date,
               COUNT(*) FILTER (WHERE crash_date IS NULL) AS date_missing
        FROM read_parquet(?)
        WHERE crash_date IS NULL
           OR EXTRACT(YEAR FROM crash_date) IN ({years_sql})
        """,
        [str(DATA)],
    ).fetchone()
    facts = [
        ("population_rows_in_plan_years", rows[0]),
        ("crash_date_missing_or_default_rows_before_year_filter", rows[3]),
        ("observed_first_date_in_plan_years", rows[1]),
        ("observed_last_date_in_plan_years", rows[2]),
    ]

    per_year = con.execute(
        f"""
        SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
               COUNT(*) AS rows,
               MIN(crash_date) AS first_date,
               MAX(crash_date) AS last_date,
               COUNT(*) FILTER (WHERE number_of_persons_killed IS NULL) AS killed_missing
        FROM read_parquet(?)
        WHERE EXTRACT(YEAR FROM crash_date) IN ({years_sql})
        GROUP BY year
        ORDER BY year
        """,
        [str(DATA)],
    ).fetchall()
    by_year = {row[0]: row for row in per_year}
    for year in years:
        row = by_year.get(year)
        if row is None:
            facts.extend(
                [
                    (f"rows_{year}", 0),
                    (f"date_coverage_{year}", "no rows"),
                    (f"number_of_persons_killed_missing_rows_{year}", 0),
                ]
            )
        else:
            facts.extend(
                [
                    (f"rows_{year}", row[1]),
                    (f"date_coverage_{year}", f"{row[2]} through {row[3]}"),
                    (f"number_of_persons_killed_missing_rows_{year}", row[4]),
                ]
            )

    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

con.close()
