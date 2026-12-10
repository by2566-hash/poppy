import csv
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DATA = str(ROOT / "data" / "crashes.parquet")
OUT = Path(__file__).resolve().parent

con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{DATA.replace(chr(39), chr(39) * 2)}')")

date_bounds = con.execute(
    """
    SELECT MIN(crash_date), MAX(crash_date), COUNT(*) FILTER (WHERE crash_date IS NULL)
    FROM crashes
    """
).fetchone()

# Borough is checked before the Queens filter on all dated rows, by year.
coverage = con.execute(
    """
    SELECT year(crash_date) AS yr, MIN(crash_date), MAX(crash_date), COUNT(*) AS all_rows,
           COUNT(*) FILTER (WHERE borough IS NULL OR trim(borough) = '' OR
               lower(trim(borough)) IN ('unknown','unspecified','not known','n/a','na','null','none','missing')) AS borough_missing,
           COUNT(*) FILTER (WHERE borough IS NOT NULL AND trim(borough) <> '' AND
               lower(trim(borough)) NOT IN ('bronx','brooklyn','manhattan','queens','staten island',
                   'unknown','unspecified','not known','n/a','na','null','none','missing')) AS borough_unexpected
    FROM crashes
    WHERE crash_date IS NOT NULL
    GROUP BY yr ORDER BY yr
    """
).fetchall()

facts = []
def add(fact, value):
    facts.append((fact, value))

add("file_date_min", date_bounds[0])
add("file_date_max", date_bounds[1])
add("rows_with_missing_crash_date_all_boroughs_unassignable_to_year", date_bounds[2])
add("calendar_years_present", ",".join(str(row[0]) for row in coverage))

for yr, min_date, max_date, all_rows, borough_missing, borough_unexpected in coverage:
    add(f"all_crash_rows_year_{yr}", all_rows)
    add(f"borough_missing_or_unknown_rows_before_filter_year_{yr}", borough_missing)
    add(f"borough_unexpected_or_impossible_rows_before_filter_year_{yr}", borough_unexpected)
    # Mark only calendar-boundary truncation visible in the file's date range.
    partial = (min_date.month != 1 or min_date.day != 1) if yr == coverage[0][0] else False
    partial = partial or ((max_date.month != 12 or max_date.day != 31) if yr == coverage[-1][0] else False)
    if partial:
        add(f"partial_calendar_year_{yr}_date_range", f"{min_date} through {max_date}")

# Check the final population after the planned borough filter. Dates with NULL
# cannot be assigned to a year, so they are reported separately.
queens = con.execute(
    """
    SELECT COUNT(*) AS total,
           COUNT(*) FILTER (WHERE crash_date IS NULL) AS missing_date,
           COUNT(*) FILTER (WHERE crash_date = DATE '1900-01-01' OR crash_date = DATE '0001-01-01') AS default_date,
           COUNT(*) FILTER (WHERE lower(trim(coalesce(borough, ''))) NOT IN ('queens')) AS unexpected_borough
    FROM crashes WHERE lower(trim(coalesce(borough, ''))) = 'queens'
    """
).fetchone()
add("queens_population_rows_all_dates", queens[0])
queens_variants = con.execute(
    "SELECT COUNT(*) FROM crashes WHERE lower(trim(coalesce(borough, ''))) = 'queens' AND borough <> 'Queens'"
).fetchone()[0]
add("queens_rows_with_noncanonical_case_or_spacing_normalized_into_population", queens_variants)
add("queens_population_rows_missing_crash_date_unassignable_to_year", queens[1])
add("queens_population_rows_at_default_crash_date", queens[2])
add("queens_population_rows_with_unexpected_borough_after_filter", queens[3])

year_counts = con.execute(
    """
    SELECT year(crash_date) AS yr, COUNT(*) AS rows
    FROM crashes
    WHERE lower(trim(coalesce(borough, ''))) = 'queens' AND crash_date IS NOT NULL
    GROUP BY yr ORDER BY yr
    """
).fetchall()
for yr, count in year_counts:
    add(f"queens_population_crash_rows_year_{yr}", count)

for column in ("number_of_cyclist_injured", "number_of_cyclist_killed"):
    missing_total = con.execute(
        f"SELECT COUNT(*) FROM crashes WHERE lower(trim(coalesce(borough, ''))) = 'queens' AND crash_date IS NOT NULL AND {column} IS NULL"
    ).fetchone()[0]
    add(f"queens_population_rows_missing_{column}", missing_total)
    missing_by_year = con.execute(
        f"""
        SELECT year(crash_date), COUNT(*) FROM crashes
        WHERE lower(trim(coalesce(borough, ''))) = 'queens' AND crash_date IS NOT NULL AND {column} IS NULL
        GROUP BY 1 ORDER BY 1
        """
    ).fetchall()
    for yr, count in missing_by_year:
        add(f"queens_population_rows_missing_{column}_year_{yr}", count)

for plan_id in (1, 2):
    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
