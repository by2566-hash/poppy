import csv
import duckdb


con = duckdb.connect()
con.execute("SET preserve_insertion_order = true")
source = "read_parquet('./data/crashes.parquet')"
rows = []

null_dates = con.execute(
    f"SELECT count(*) FROM {source} WHERE crash_date IS NULL"
).fetchone()[0]
rows.append(("crash_date_missing_all_file", null_dates))

year_rows = con.execute(
    f"""
    SELECT year(crash_date) AS year,
           count(*) AS date_range_rows,
           count(*) FILTER (WHERE number_of_persons_injured IS NOT NULL) AS used_rows,
           count(*) FILTER (WHERE number_of_persons_injured IS NULL) AS missing_injury_rows,
           min(crash_date) AS first_date,
           max(crash_date) AS last_date
    FROM {source}
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY year(crash_date)
    ORDER BY year
    """
).fetchall()

for year, date_rows, used_rows, missing_rows, first_date, last_date in year_rows:
    rows.append((f"year_{year}_date_range_rows", date_rows))
    rows.append((f"year_{year}_final_population_rows", used_rows))
    rows.append((f"year_{year}_missing_injury_rows", missing_rows))
    rows.append((f"year_{year}_first_date", first_date))
    rows.append((f"year_{year}_last_date", last_date))
    partial = str(first_date) != f"{year}-01-01" or str(last_date) != f"{year}-12-31"
    rows.append((f"year_{year}_boundary_coverage_partial", str(partial).lower()))

date_summary = con.execute(
    f"""
    SELECT count(*) AS date_rows,
           count(*) FILTER (WHERE number_of_persons_injured IS NOT NULL) AS used_rows,
           count(*) FILTER (WHERE number_of_persons_injured IS NULL) AS missing_injury_rows
    FROM {source}
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    """
).fetchone()
rows.extend([
    ("date_range_rows_total_before_injury_filter", date_summary[0]),
    ("final_population_rows_total", date_summary[1]),
    ("number_of_persons_injured_missing_rows_in_date_range", date_summary[2]),
    ("crash_date_type_and_invalid_values", "DATE type; impossible dates cannot be represented, and no unknown text values are possible"),
    ("number_of_persons_injured_other_missing_forms", "not applicable: INTEGER column; NULL is the missing form"),
    ("number_of_persons_injured_default_value_check", "not tabulated by value, per plan requirement for injury measures"),
])

with open("./out/check_1.csv", "w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["fact", "value"])
    writer.writerows(rows)
