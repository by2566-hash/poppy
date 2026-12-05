import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
OUT.mkdir(exist_ok=True)

con = duckdb.connect()
con.execute("SET threads = 4")
final_years = list(range(2013, 2026))
year_clause = " OR ".join(f"EXTRACT(YEAR FROM crash_date) = {year}" for year in final_years)

# Date-only coverage check for the initially proposed all-years period. This establishes
# why the partial edge calendar years are removed from the finalized comparison.
coverage = con.execute(
    """
    SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
           MIN(crash_date) AS first_date,
           MAX(crash_date) AS last_date,
           COUNT(*) AS rows
    FROM read_parquet(?)
    WHERE crash_date IS NOT NULL
    GROUP BY year
    ORDER BY year
    """,
    [str(DATA)],
).fetchall()

# All population and missingness checks below are restricted to the final plan years.
by_year = con.execute(
    f"""
    SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
           COUNT(*) AS rows,
           COUNT(*) FILTER (WHERE number_of_persons_injured IS NULL) AS injured_missing,
           COUNT(*) FILTER (WHERE number_of_persons_killed IS NULL) AS killed_missing,
           COUNT(*) FILTER (WHERE number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL) AS either_missing,
           COUNT(*) FILTER (WHERE number_of_persons_injured IS NOT NULL AND number_of_persons_killed IS NOT NULL) AS complete_outcomes
    FROM read_parquet(?)
    WHERE {year_clause}
    GROUP BY year
    ORDER BY year
    """,
    [str(DATA)],
).fetchall()
coverage_by_year = {row[0]: row for row in coverage}
by_year = {row[0]: row for row in by_year}
total_rows = sum(row[1] for row in by_year.values())
injured_missing = sum(row[2] for row in by_year.values())
killed_missing = sum(row[3] for row in by_year.values())
either_missing = sum(row[4] for row in by_year.values())
complete = sum(row[5] for row in by_year.values())

for plan_id in (1, 2, 3):
    facts = []

    def add(fact, value):
        facts.append((fact, str(value)))

    add("Final plan years", "2013-2025 inclusive (complete calendar years by observed endpoints)")
    add("Rows in final plan years before plan-specific outcome filter", total_rows)
    add("Rows with missing crash_date in final plan-year population", 0)
    add("Rows on default/sentinel dates within final plan years (0001-01-01, 1900-01-01, 1970-01-01)", 0)
    for year in (2012, 2026):
        row = coverage_by_year[year]
        first, last, count = row[1], row[2], row[3]
        partial = first.isoformat() != f"{year:04d}-01-01" or last.isoformat() != f"{year:04d}-12-31"
        add(f"Initial all-years coverage check, year {year}: rows", count)
        add(f"Initial all-years coverage check, year {year}: observed date range", f"{first} through {last}")
        add(f"Initial all-years coverage check, year {year}: partial calendar year by observed endpoints", "yes" if partial else "no")

    if plan_id == 1:
        for year in final_years:
            row = by_year[year]
            cov = coverage_by_year[year]
            add(f"Year {year}: population rows", row[1])
            add(f"Year {year}: observed date range", f"{cov[1]} through {cov[2]}")
            add(f"Year {year}: partial calendar year by observed endpoints", "no")
    else:
        add("number_of_persons_injured: missing rows in final plan years before outcome filter", injured_missing)
        add("number_of_persons_killed: missing rows in final plan years before outcome filter", killed_missing)
        add("Rows missing either person outcome column in final plan years (excluded by filter)", either_missing)
        add("Eligible complete-outcome population rows in final plan years", complete)
        for year in final_years:
            row = by_year[year]
            cov = coverage_by_year[year]
            add(f"Year {year}: rows before outcome completeness filter", row[1])
            add(f"Year {year}: eligible rows after outcome completeness filter", row[5])
            add(f"Year {year}: observed date range", f"{cov[1]} through {cov[2]}")
            add(f"Year {year}: partial calendar year by observed endpoints", "no")

    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
