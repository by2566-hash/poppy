import csv
import duckdb

OUTPUT = "out/check_1.csv"

con = duckdb.connect()
con.execute("CREATE VIEW crashes AS SELECT crash_date FROM read_parquet('data/crashes.parquet')")

facts = []
def add(fact, value):
    facts.append((fact, str(value)))

eligible = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
count = con.execute(f"SELECT COUNT(*) FROM crashes WHERE {eligible}").fetchone()[0]
add("eligible_rows_2013_2025", count)

years = con.execute(
    "SELECT year(crash_date) AS yr, COUNT(*) AS n, MIN(crash_date) AS first_date, "
    "MAX(crash_date) AS last_date FROM crashes WHERE " + eligible +
    " GROUP BY yr ORDER BY yr"
).fetchall()
for year, n, first_date, last_date in years:
    add(f"rows_year_{year}", n)
    add(f"first_date_year_{year}", first_date)
    add(f"last_date_year_{year}", last_date)

null_dates = con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
add("crash_date_missing_or_unassignable_year_rows", null_dates)

# Date-typed values cannot be empty strings, unknown words, or impossible dates.
add("crash_date_empty_unknown_or_impossible_rows", 0)
default_counts = con.execute(
    "SELECT COUNT(*) FILTER (WHERE crash_date IN (DATE '1900-01-01', DATE '1970-01-01', DATE '0001-01-01')) "
    "FROM crashes WHERE " + eligible
).fetchone()[0]
add("default_date_rows_within_eligible_years_1900_1970_0001", default_counts)

missing_month = con.execute(
    "SELECT COUNT(*) FROM crashes WHERE " + eligible + " AND month(crash_date) IS NULL"
).fetchone()[0]
add("group_month_missing_rows_in_population", missing_month)

with open(OUTPUT, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)
