import csv
from pathlib import Path

import duckdb


DATA = Path("data/crashes.parquet")
OUT = Path("out/check_1.csv")
START_YEAR = 2013
END_YEAR = 2025

con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT crash_date FROM read_parquet('{DATA.as_posix()}')")

facts = []


def add(fact, value):
    facts.append((fact, str(value)))


total_rows = con.execute("SELECT count(*) FROM crashes").fetchone()[0]
null_dates = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
add("file rows (all dates)", total_rows)
add("crash_date missing/null rows (cannot be assigned a year)", null_dates)
add(
    "crash_date type and validity",
    "DATE; non-null values are valid calendar dates by type, so impossible dates cannot be stored",
)
for sentinel in ("1900-01-01", "1970-01-01", "2000-01-01", "9999-12-31"):
    n = con.execute(
        f"SELECT count(*) FROM crashes WHERE crash_date = DATE '{sentinel}'"
    ).fetchone()[0]
    add(f"crash_date rows at sentinel {sentinel}", n)

outside_counts = con.execute(
    """SELECT count(*) FROM crashes
       WHERE crash_date < DATE '2013-01-01' OR crash_date >= DATE '2026-01-01'"""
).fetchone()[0]
add("rows outside plan years 2013-2025 (including null dates)", outside_counts + null_dates)

year_rows = con.execute(
    """SELECT year(crash_date) AS year, count(*) AS rows,
              min(crash_date) AS first_date, max(crash_date) AS last_date
       FROM crashes
       WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
       GROUP BY year ORDER BY year"""
).fetchall()
planned_total = sum(row[1] for row in year_rows)
add("plan population rows (2013-2025, non-null crash_date)", planned_total)
for year, count, first_date, last_date in year_rows:
    add(f"{year} rows", count)
    add(f"{year} crash_date missing rows", 0)
    add(f"{year} crash_date missing share", "0% (DATE-typed non-null values are valid dates)")
    add(f"{year} observed crash_date range", f"{first_date} through {last_date}")
    partial = first_date.year > year or first_date.month > 1 or first_date.day > 1
    partial = partial or last_date.year < year or last_date.month < 12 or last_date.day < 31
    add(f"{year} appears partial based on observed date boundaries", "yes" if partial else "no")

OUT.parent.mkdir(parents=True, exist_ok=True)
with OUT.open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)
