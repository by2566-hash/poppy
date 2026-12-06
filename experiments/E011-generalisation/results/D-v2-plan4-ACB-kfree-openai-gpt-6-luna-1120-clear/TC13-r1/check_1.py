import csv
from datetime import date
from pathlib import Path

import duckdb


DATA = Path("data/crashes.parquet")
OUT = Path("out/check_1.csv")

con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, contributing_factor_vehicle_1, number_of_persons_injured FROM read_parquet('{DATA.as_posix()}')")

facts = []


def add(fact, value):
    facts.append((fact, value))


add("date range used", "2013-01-01 through 2025-12-31 inclusive")
add("file date coverage", str(con.execute("SELECT min(crash_date), max(crash_date) FROM crashes").fetchone()))
add("rows with missing crash_date", con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0])
add("rows with default crash_date 1900-01-01 or 1970-01-01", con.execute("SELECT count(*) FROM crashes WHERE crash_date IN (DATE '1900-01-01', DATE '1970-01-01')").fetchone()[0])

year_rows = con.execute("""
    SELECT year(crash_date) AS year,
           min(crash_date) AS first_date,
           max(crash_date) AS last_date,
           count(*) AS all_crash_rows
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY 1 ORDER BY 1
""").fetchall()
for year, first_date, last_date, count in year_rows:
    partial = first_date > date(year, 1, 1) or last_date < date(year, 12, 31)
    add(f"year {year}: all crash rows; first and last observed dates", f"{count}; {first_date} to {last_date}")
    add(f"year {year}: file covers only part of calendar year", "yes" if partial else "no")

factor_check = con.execute("""
    SELECT count(*) AS in_year_rows,
           count(*) FILTER (WHERE contributing_factor_vehicle_1 IS NULL
             OR lower(trim(contributing_factor_vehicle_1)) IN ('', 'unknown', 'unspecified', 'not stated', 'n/a', 'na')) AS missing_or_unknown,
           count(*) FILTER (WHERE lower(trim(coalesce(contributing_factor_vehicle_1, ''))) = '') AS null_or_empty,
           count(*) FILTER (WHERE lower(trim(coalesce(contributing_factor_vehicle_1, ''))) IN ('unknown', 'unspecified', 'not stated', 'n/a', 'na')) AS unknown_tokens,
           count(*) FILTER (WHERE lower(trim(coalesce(contributing_factor_vehicle_1, ''))) = 'driver inattention/distraction') AS exact_normalized_match
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
""").fetchone()
for label, value in zip(("rows in years before first-factor filter", "first-factor missing/unknown in years", "first-factor NULL/empty in years", "first-factor unknown tokens in years", "rows matching normalized requested first factor in years"), factor_check):
    add(label, value)

selected = con.execute("""
    SELECT year(crash_date) AS year,
           count(*) AS factor_and_year_rows,
           count(*) FILTER (WHERE number_of_persons_injured IS NULL) AS missing_injury_count,
           count(*) FILTER (WHERE number_of_persons_injured < 0) AS impossible_negative_injury_count
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
      AND lower(trim(coalesce(contributing_factor_vehicle_1, ''))) = 'driver inattention/distraction'
    GROUP BY 1 ORDER BY 1
""").fetchall()
for year, rows, missing, negative in selected:
    add(f"year {year}: rows after date and normalized factor filters, before injury-count exclusion", rows)
    add(f"year {year}: missing number_of_persons_injured among those rows", missing)
    add(f"year {year}: negative (impossible) number_of_persons_injured among those rows", negative)
    add(f"year {year}: rows retained with nonmissing, nonnegative injury count", rows - missing - negative)

totals = con.execute("""
    SELECT count(*) AS candidate_rows,
           count(*) FILTER (WHERE number_of_persons_injured IS NULL) AS missing,
           count(*) FILTER (WHERE number_of_persons_injured < 0) AS negative
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
      AND lower(trim(coalesce(contributing_factor_vehicle_1, ''))) = 'driver inattention/distraction'
""").fetchone()
add("all years 2013-2025: rows after date and normalized factor filters, before injury-count exclusion", totals[0])
add("all years 2013-2025: missing number_of_persons_injured among those rows", totals[1])
add("all years 2013-2025: negative (impossible) number_of_persons_injured among those rows", totals[2])
add("all years 2013-2025: rows retained with nonmissing, nonnegative injury count", totals[0] - totals[1] - totals[2])

OUT.parent.mkdir(parents=True, exist_ok=True)
with OUT.open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)
