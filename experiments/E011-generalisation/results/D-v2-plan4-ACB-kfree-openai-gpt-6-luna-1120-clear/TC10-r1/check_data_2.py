import csv
import duckdb


con = duckdb.connect()
source = "read_parquet('./data/crashes.parquet')"
facts = []

null_dates = con.execute(
    f"SELECT count(*) FROM {source} WHERE crash_date IS NULL"
).fetchone()[0]
facts.append(("crash_date_missing_all_file", null_dates))

years = con.execute(
    f"""
    SELECT year(crash_date) AS year,
           count(*) AS date_range_rows,
           count(*) FILTER (WHERE number_of_persons_injured IS NOT NULL) AS used_rows,
           count(*) FILTER (WHERE number_of_persons_injured IS NULL) AS missing_rows,
           min(crash_date) AS first_date,
           max(crash_date) AS last_date
    FROM {source}
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY year(crash_date)
    ORDER BY year
    """
).fetchall()

for year, date_rows, used_rows, missing_rows, first_date, last_date in years:
    facts.extend([
        (f"year_{year}_date_range_rows", date_rows),
        (f"year_{year}_final_population_rows", used_rows),
        (f"year_{year}_missing_injury_rows", missing_rows),
        (f"year_{year}_first_date", first_date),
        (f"year_{year}_last_date", last_date),
        (f"year_{year}_boundary_coverage_partial", str(
            str(first_date) != f"{year}-01-01" or str(last_date) != f"{year}-12-31"
        ).lower()),
    ])

summary = con.execute(
    f"""
    SELECT count(*) AS date_rows,
           count(*) FILTER (WHERE number_of_persons_injured IS NOT NULL) AS used_rows,
           count(*) FILTER (WHERE number_of_persons_injured IS NULL) AS missing_rows
    FROM {source}
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    """
).fetchone()
facts.extend([
    ("date_range_rows_total_before_injury_filter", summary[0]),
    ("final_population_rows_total", summary[1]),
    ("number_of_persons_injured_missing_rows_in_date_range", summary[2]),
    ("crash_date_type_and_invalid_values", "DATE type; impossible dates cannot be represented, and no unknown text values are possible"),
    ("number_of_persons_injured_other_missing_forms", "not applicable: INTEGER column; NULL is the missing form"),
    ("number_of_persons_injured_default_value_check", "not tabulated by value, per plan requirement for injury measures"),
])

with open("./out/check_2.csv", "w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)
