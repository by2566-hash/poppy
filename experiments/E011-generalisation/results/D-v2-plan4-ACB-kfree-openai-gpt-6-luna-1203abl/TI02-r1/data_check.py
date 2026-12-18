import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"

con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, borough FROM read_parquet('{DATA}')")

# Date-null rows cannot be assigned to a requested year and are counted separately.
date_null = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
period_rows = con.execute(
    "SELECT count(*) FROM crashes WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
).fetchone()[0]
by_year = con.execute(
    """SELECT year(crash_date) AS yr, count(*) AS n, min(crash_date) AS first_date,
              max(crash_date) AS last_date
       FROM crashes
       WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
       GROUP BY yr ORDER BY yr"""
).fetchall()

borough_checks = con.execute(
    """SELECT
         count(*) FILTER (WHERE borough IS NULL) AS null_count,
         count(*) FILTER (WHERE borough IS NOT NULL AND trim(borough) = '') AS blank_count,
         count(*) FILTER (WHERE upper(trim(coalesce(borough, ''))) IN
           ('UNKNOWN', 'UNKN', 'NOT KNOWN', 'NOT SPECIFIED', 'UNSPECIFIED', 'N/A', 'NA', 'NONE', 'NULL')) AS unknown_count,
         count(*) FILTER (WHERE borough IS NOT NULL AND trim(borough) <> '' AND
           upper(trim(borough)) NOT IN ('BRONX', 'BROOKLYN', 'MANHATTAN', 'QUEENS', 'STATEN ISLAND') AND
           upper(trim(borough)) NOT IN ('UNKNOWN', 'UNKN', 'NOT KNOWN', 'NOT SPECIFIED', 'UNSPECIFIED', 'N/A', 'NA', 'NONE', 'NULL')) AS unrecognized_count
       FROM crashes
       WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"""
).fetchone()

facts = [
    ("rows_in_period_2013_2025", period_rows),
    ("crash_date_null_all_file_rows_not_assignable_to_year", date_null),
]
years_observed = {row[0] for row in by_year}
for year in range(2013, 2026):
    row = next((r for r in by_year if r[0] == year), None)
    facts.append((f"rows_in_year_{year}", 0 if row is None else row[1]))
    if row is None:
        facts.append((f"coverage_{year}", "no dated rows observed"))
    else:
        first, last = row[2], row[3]
        expected_first = f"{year}-01-01"
        expected_last = f"{year}-12-31"
        complete_edges = str(first) == expected_first and str(last) == expected_last
        facts.append((f"coverage_{year}", f"observed {first} through {last}; year-edge coverage={'both edges observed' if complete_edges else 'partial at one or both edges'}"))

labels = ["borough_null", "borough_blank", "borough_unknown_word", "borough_unrecognized_value"]
for label, value in zip(labels, borough_checks):
    facts.append((f"{label}_rows_in_period", value))
facts.append(("borough_rows_combined_as_not_recorded_or_other_in_period", sum(borough_checks)))

for option_id in (1, 2):
    with (OUT / f"check_{option_id}.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
