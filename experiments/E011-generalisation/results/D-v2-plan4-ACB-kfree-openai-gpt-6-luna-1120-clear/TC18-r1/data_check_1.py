import csv
import json
from pathlib import Path

import duckdb


DATA = "data/crashes.parquet"
OUT = Path("out/check_1.csv")
YEARS = range(2013, 2026)
CANONICAL_BOROUGHS = {"BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND"}
UNKNOWN_BOROUGH_LABELS = {"UNKNOWN", "UNKN", "N/A", "NA", "NONE", "NULL", "UNSPECIFIED"}

con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, borough, number_of_persons_injured, number_of_pedestrians_injured FROM read_parquet('{DATA}')")
rows = []


def add(fact, value):
    rows.append((fact, value if isinstance(value, str) else json.dumps(value)))


total = con.execute(
    "SELECT count(*) FROM crashes WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
).fetchone()[0]
add("population_rows_2013_2025", total)

year_rows = con.execute(
    "SELECT year(crash_date) AS yr, count(*) AS n, min(crash_date), max(crash_date) "
    "FROM crashes WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' "
    "GROUP BY yr ORDER BY yr"
).fetchall()
by_year = {int(row[0]): (int(row[1]), row[2].isoformat(), row[3].isoformat()) for row in year_rows}
for year in YEARS:
    count, first, last = by_year.get(year, (0, "none", "none"))
    add(f"rows_{year}", count)
    add(f"date_coverage_{year}", {"first": first, "last": last, "partial_calendar_year": count > 0 and (first != f"{year}-01-01" or last != f"{year}-12-31")})

null_date_count = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
add("crash_date_missing_rows_unassignable_to_year", null_date_count)

borough_rows = con.execute(
    "SELECT borough, count(*) FROM crashes "
    "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' "
    "GROUP BY borough ORDER BY borough NULLS FIRST"
).fetchall()
null_borough = sum(int(n) for value, n in borough_rows if value is None)
blank_borough = sum(int(n) for value, n in borough_rows if value is not None and not value.strip())
unknown_borough = sum(int(n) for value, n in borough_rows if value is not None and value.strip().upper() in UNKNOWN_BOROUGH_LABELS)
unexpected = {
    str(value): int(n)
    for value, n in borough_rows
    if value is not None
    and value.strip()
    and value.strip().upper() not in CANONICAL_BOROUGHS
    and value.strip().upper() not in UNKNOWN_BOROUGH_LABELS
}
add("borough_null_rows_in_population", null_borough)
add("borough_blank_or_whitespace_rows_in_population", blank_borough)
add("borough_unknown_marker_rows_in_population", unknown_borough)
add("borough_other_noncanonical_values_and_row_counts", unexpected)

for column in ("number_of_persons_injured", "number_of_pedestrians_injured"):
    missing = con.execute(
        f"SELECT count(*) FROM crashes WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' AND {column} IS NULL"
    ).fetchone()[0]
    add(f"{column}_missing_rows_in_population", int(missing))

with OUT.open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(rows)

print(f"Wrote {OUT} with {len(rows)} facts")
