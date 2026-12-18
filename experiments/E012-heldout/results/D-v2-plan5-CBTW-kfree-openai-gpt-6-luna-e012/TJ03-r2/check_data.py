import csv
import duckdb


con = duckdb.connect()
con.execute("CREATE VIEW crashes AS SELECT crash_date, number_of_persons_killed FROM 'data/crashes.parquet'")

# This is a data-quality/coverage check only: it deliberately does not inspect
# the value distribution of any death field or calculate an outcome total.
year_rows = con.execute("""
    SELECT year(crash_date) AS yr,
           count(*) AS row_count,
           count(*) FILTER (WHERE number_of_persons_killed IS NULL) AS killed_missing,
           min(crash_date) AS first_date,
           max(crash_date) AS last_date
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY yr ORDER BY yr
""").fetchall()
date_nulls = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
overall = con.execute("""
    SELECT count(*) AS rows_in_years,
           count(*) FILTER (WHERE number_of_persons_killed IS NULL) AS killed_missing,
           min(crash_date), max(crash_date)
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
""").fetchone()

facts = [
    ("target_population_rows_2013_2025", overall[0]),
    ("crash_date_null_rows_in_file_year_unknown", date_nulls),
    ("crash_date_impossible_values", "0; DATE-typed column cannot store an impossible calendar date"),
    ("valid_crash_date_range_in_population", f"{overall[2]} through {overall[3]}"),
    ("number_of_persons_killed_missing_in_population", overall[1]),
]
for year, count, missing, first_date, last_date in year_rows:
    facts.extend([
        (f"rows_{year}", count),
        (f"number_of_persons_killed_missing_rows_{year}", missing),
        (f"number_of_persons_killed_missing_share_{year}", f"{missing / count:.8%}"),
        (f"crash_date_year_group_rows_{year}", count),
        (f"crash_date_coverage_{year}", f"{first_date} through {last_date}"),
    ])

with open("out/check_1.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["fact", "value"])
    w.writerows(facts)
with open("out/check_2.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["fact", "value"])
    w.writerows(facts)
