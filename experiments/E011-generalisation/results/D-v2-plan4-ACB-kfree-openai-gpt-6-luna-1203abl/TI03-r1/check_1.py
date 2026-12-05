import csv
from pathlib import Path

import duckdb


DATA = Path("data/crashes.parquet")
OUT = Path("out/check_1.csv")

con = duckdb.connect()
source = str(DATA).replace("'", "''")
period = f"read_parquet('{source}')"
facts = []

missing = con.execute(
    f"SELECT count(*) FROM {period} WHERE crash_date IS NULL"
).fetchone()[0]
facts.append(("rows_missing_crash_date_in_file (year cannot be assigned)", missing))

rows_in_years = con.execute(
    f"""SELECT count(*) FROM {period}
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'"""
).fetchone()[0]
facts.append(("rows_with_crash_date_in_2013_2025", rows_in_years))

sentinels = con.execute(
    f"""SELECT count(*) FROM {period}
        WHERE crash_date IN (DATE '1900-01-01', DATE '1970-01-01')
          AND crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'"""
).fetchone()[0]
facts.append(("rows_at_checked_default_dates_1900_or_1970_within_plan_years", sentinels))

annual = con.execute(
    f"""SELECT year(crash_date) AS yr, count(*) AS n,
                  min(crash_date) AS first_observed_date,
                  max(crash_date) AS last_observed_date
           FROM {period}
           WHERE crash_date >= DATE '2013-01-01'
             AND crash_date < DATE '2026-01-01'
           GROUP BY yr ORDER BY yr"""
).fetchall()
annual_map = {int(row[0]): row for row in annual}
for year in range(2013, 2026):
    row = annual_map.get(year)
    if row:
        first, last = row[2].isoformat(), row[3].isoformat()
        expected_first, expected_last = f"{year}-01-01", f"{year}-12-31"
        status = "observed boundary dates cover calendar year" if first == expected_first and last == expected_last else "observed dates do not span full calendar-year boundaries; partial coverage or missing boundary-period records"
        facts.append((f"year_{year}_rows", row[1]))
        facts.append((f"year_{year}_observed_date_range", f"{first} to {last}"))
        facts.append((f"year_{year}_observed_calendar_coverage", status))
    else:
        facts.append((f"year_{year}_rows", 0))
        facts.append((f"year_{year}_observed_date_range", "no dated rows"))
        facts.append((f"year_{year}_observed_calendar_coverage", "no observed coverage"))

with OUT.open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)
