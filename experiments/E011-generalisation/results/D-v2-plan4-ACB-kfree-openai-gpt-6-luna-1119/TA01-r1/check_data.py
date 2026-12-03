import csv
import duckdb


con = duckdb.connect()
con.execute("CREATE VIEW crashes AS SELECT crash_date, borough, number_of_cyclist_injured, number_of_cyclist_killed FROM read_parquet('./data/crashes.parquet')")

facts = []


def add(fact, value):
    facts.append((fact, value))


coverage = con.execute(
    "SELECT min(crash_date), max(crash_date), count(*) FILTER (WHERE crash_date IS NULL) FROM crashes"
).fetchone()
first_date, last_date, no_date = coverage
add("coverage_first_crash_date", str(first_date))
add("coverage_last_crash_date", str(last_date))
add("rows_with_missing_crash_date_unassignable_to_year", no_date)

years = con.execute(
    "SELECT DISTINCT year(crash_date) AS yr FROM crashes WHERE crash_date IS NOT NULL ORDER BY yr"
).fetchall()
year_values = [row[0] for row in years]
add("years_in_plan", ",".join(map(str, year_values)))
if year_values:
    add("first_year_partial", str(first_date) if first_date.year in year_values and first_date.month != 1 or (first_date.year in year_values and (first_date.month, first_date.day) != (1, 1)) else "no")
    add("last_year_partial", str(last_date) if (last_date.month, last_date.day) != (12, 31) else "no")

rows = con.execute(
    """
    SELECT year(crash_date) AS yr,
           count(*) AS dated_crash_rows,
           count(*) FILTER (WHERE borough IS NULL OR trim(borough) = '' OR upper(trim(borough)) IN
             ('UNKNOWN', 'UNSPECIFIED', 'N/A', 'NA', 'NONE', 'NULL', 'NOT REPORTED', 'NOT KNOWN')) AS borough_missing_or_default,
           count(*) FILTER (WHERE borough IS NOT NULL AND trim(borough) <> '' AND upper(trim(borough)) NOT IN
             ('BRONX', 'BROOKLYN', 'MANHATTAN', 'QUEENS', 'STATEN ISLAND')) AS borough_invalid_or_default,
           count(*) FILTER (WHERE upper(trim(coalesce(borough, ''))) = 'QUEENS') AS queens_crash_rows,
           count(*) FILTER (WHERE upper(trim(coalesce(borough, ''))) = 'QUEENS'
             AND (number_of_cyclist_injured IS NULL OR number_of_cyclist_killed IS NULL)) AS queens_rows_missing_any_cyclist_outcome,
           count(*) FILTER (WHERE upper(trim(coalesce(borough, ''))) = 'QUEENS'
             AND number_of_cyclist_injured IS NULL) AS queens_rows_missing_cyclist_injured,
           count(*) FILTER (WHERE upper(trim(coalesce(borough, ''))) = 'QUEENS'
             AND number_of_cyclist_killed IS NULL) AS queens_rows_missing_cyclist_killed
    FROM crashes
    WHERE crash_date IS NOT NULL
    GROUP BY yr ORDER BY yr
    """
).fetchall()

for yr, dated, borough_missing, borough_invalid, queens, missing_any, missing_injured, missing_killed in rows:
    prefix = f"year_{yr}_"
    add(prefix + "dated_crash_rows", dated)
    add(prefix + "borough_missing_or_default_rows_pre_filter", borough_missing)
    add(prefix + "borough_invalid_or_default_rows_pre_filter", borough_invalid)
    add(prefix + "queens_crash_rows", queens)
    add(prefix + "queens_rows_missing_any_cyclist_outcome", missing_any)
    add(prefix + "queens_rows_missing_cyclist_injured", missing_injured)
    add(prefix + "queens_rows_missing_cyclist_killed", missing_killed)
    add(prefix + "final_population_rows_with_both_outcomes", queens - missing_any)

complete_years = [yr for yr in year_values if first_date.year < yr < last_date.year]
if complete_years:
    first_complete, last_complete = min(complete_years), max(complete_years)
    summary = con.execute(
        """
        SELECT count(*) AS all_rows,
               count(*) FILTER (WHERE borough IS NULL OR trim(borough) = '' OR upper(trim(borough)) IN
                 ('UNKNOWN', 'UNSPECIFIED', 'N/A', 'NA', 'NONE', 'NULL', 'NOT REPORTED', 'NOT KNOWN')) AS missing_borough,
               count(*) FILTER (WHERE borough IS NOT NULL AND trim(borough) <> '' AND upper(trim(borough)) NOT IN
                 ('BRONX', 'BROOKLYN', 'MANHATTAN', 'QUEENS', 'STATEN ISLAND')) AS invalid_borough
        FROM crashes
        WHERE crash_date >= make_date(?, 1, 1) AND crash_date < make_date(?, 1, 1)
        """,
        [first_complete, last_complete + 1],
    ).fetchone()
    add("complete_year_range", f"{first_complete}-{last_complete}")
    add("complete_years_dated_crash_rows_total", summary[0])
    add("complete_years_borough_missing_or_default_rows_pre_filter_total", summary[1])
    add("complete_years_borough_missing_or_default_share_of_dated_rows_pre_filter", summary[1] / summary[0])
    add("complete_years_borough_invalid_or_default_rows_pre_filter_total", summary[2])

with open('./out/check_1.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['fact', 'value'])
    writer.writerows(facts)
with open('./out/check_2.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['fact', 'value'])
    writer.writerows(facts)
