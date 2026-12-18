import csv
from datetime import date, timedelta

import duckdb

DATA = "data/crashes.parquet"
YEARS = range(2012, 2026)
OUT = "out"


def first_sunday_in_november(year):
    first = date(year, 11, 1)
    return first + timedelta(days=(6 - first.weekday()) % 7)


con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT crash_date FROM read_parquet('{DATA}')")
facts = []


def add(fact, value):
    facts.append((fact, value))


coverage = con.execute(
    "SELECT min(crash_date), max(crash_date) FROM crashes WHERE crash_date IS NOT NULL"
).fetchone()
add("file_date_coverage_min", str(coverage[0]))
add("file_date_coverage_max", str(coverage[1]))
add("planned_years", "2012-2025 inclusive")
add("crash_date_type", "DATE; impossible calendar dates and empty-string/word sentinels cannot be represented")
null_dates = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
add("crash_date_null_rows_unassignable_to_year", null_dates)

for year in YEARS:
    count = con.execute(
        "SELECT count(*) FROM crashes WHERE crash_date >= ? AND crash_date < ?",
        [date(year, 1, 1), date(year + 1, 1, 1)],
    ).fetchone()[0]
    add(f"rows_in_planned_year_{year}", count)
    add(f"crash_date_missing_share_in_year_{year}", "0 (NULL dates cannot be assigned to a year)")
    if count:
        lo, hi = con.execute(
            "SELECT min(crash_date), max(crash_date) FROM crashes WHERE crash_date >= ? AND crash_date < ?",
            [date(year, 1, 1), date(year + 1, 1, 1)],
        ).fetchone()
        add(f"observed_date_range_in_year_{year}", f"{lo} through {hi}")
    transition = first_sunday_in_november(year)
    windows = {
        "before": (transition - timedelta(days=7), transition),
        "after": (transition + timedelta(days=1), transition + timedelta(days=8)),
    }
    for group, (start, end) in windows.items():
        n = con.execute(
            "SELECT count(*) FROM crashes WHERE crash_date >= ? AND crash_date < ?",
            [start, end],
        ).fetchone()[0]
        add(f"rows_in_{group}_window_{year}_{start}_to_{end - timedelta(days=1)}", n)
    sentinel_count = con.execute(
        "SELECT count(*) FROM crashes WHERE crash_date >= ? AND crash_date < ? "
        "AND crash_date IN (DATE '0001-01-01', DATE '1900-01-01', DATE '1970-01-01', DATE '9999-12-31')",
        [date(year, 1, 1), date(year + 1, 1, 1)],
    ).fetchone()[0]
    add(f"crash_date_default_sentinel_rows_in_year_{year}", sentinel_count)

with open(f"{OUT}/check_1.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)

# Option 2 has the same population and date checks; retain its separate audit file.
with open(f"{OUT}/check_2.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)
