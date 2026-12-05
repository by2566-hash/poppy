import csv
import sys
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUTPUT = Path(__file__).resolve().parent / (sys.argv[1] if len(sys.argv) > 1 else "check_1.csv")
facts = []


def add(fact, value):
    facts.append((fact, str(value)))


con = duckdb.connect()
data_path = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, borough, number_of_pedestrians_injured FROM read_parquet('{data_path}')")

# Population size and actual date coverage, limited to the planned years.
year_rows = con.execute("""
    SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
           COUNT(*) AS rows,
           MIN(crash_date) AS first_date,
           MAX(crash_date) AS last_date
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year ORDER BY year
""").fetchall()
expected_years = set(range(2013, 2026))
observed_years = {row[0] for row in year_rows}
add("population rows in 2013-2025", sum(row[1] for row in year_rows))
for year, rows, first_date, last_date in year_rows:
    add(f"population rows in {year}", rows)
    add(f"date coverage in {year}", f"{first_date} through {last_date}")
for year in sorted(expected_years - observed_years):
    add(f"population rows in {year}", 0)
    add(f"date coverage in {year}", "no rows")

# Group-column quality on the entire planned population. The known borough
# labels are used only to flag nonstandard values; all observed labels/counts
# are retained as group diagnostics.
borough_rows = con.execute("""
    SELECT COALESCE(NULLIF(TRIM(borough), ''), 'Unknown') AS borough_group,
           COUNT(*) AS rows,
           COUNT(*) FILTER (WHERE borough IS NULL OR TRIM(borough) = '') AS missing_or_blank
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY borough_group ORDER BY borough_group
""").fetchall()
known_boroughs = {"BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND", "UNKNOWN"}
for value, rows, missing in borough_rows:
    add(f"borough-group rows: {value}", rows)
    if value == "Unknown":
        add("borough rows NULL or empty/whitespace", missing)
    elif value.strip().upper() not in known_boroughs:
        add(f"nonstandard borough value rows: {value}", rows)

# The denominator for each plotted borough group is its crash-row count in
# each year; record these counts to assess year-to-year denominator changes.
borough_year_rows = con.execute("""
    SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
           COALESCE(NULLIF(TRIM(borough), ''), 'Unknown') AS borough_group,
           COUNT(*) AS rows
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year, borough_group ORDER BY year, borough_group
""").fetchall()
for year, value, rows in borough_year_rows:
    add(f"denominator rows in {year}: {value}", rows)

# Filter-column quality on all rows in the planned years, before the
# pedestrian-injury-positive condition is applied. Values themselves are not
# tabulated; zero remains a meaningful non-injury value.
injury_quality = con.execute("""
    SELECT COUNT(*) FILTER (WHERE number_of_pedestrians_injured IS NULL) AS missing,
           COUNT(*) FILTER (WHERE number_of_pedestrians_injured < 0) AS impossible_negative
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
""").fetchone()
add("pedestrian-injured rows NULL", injury_quality[0])
add("pedestrian-injured rows impossible negative", injury_quality[1])

with OUTPUT.open("w", newline="", encoding="utf-8") as stream:
    writer = csv.writer(stream)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)

con.close()
