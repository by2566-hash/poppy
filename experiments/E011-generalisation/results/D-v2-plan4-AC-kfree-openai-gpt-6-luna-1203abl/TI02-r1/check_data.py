import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
YEARS = range(2013, 2026)
VALID_BOROUGHS = ("BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND")
UNKNOWN_TOKENS = ("UNKNOWN", "UNSPECIFIED", "NOT REPORTED", "N/A", "NA", "NONE", "NULL", "0")

con = duckdb.connect()
parquet_path = str(PARQUET).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{parquet_path}')")
facts = []


def add(fact, value):
    facts.append((fact, str(value)))


date_nulls = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
add("crash_date_missing_rows_before_year_filter", date_nulls)

yearly = con.execute(
    """
    SELECT year(crash_date) AS year, count(*) AS rows,
           min(crash_date) AS first_observed_date, max(crash_date) AS last_observed_date
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year(crash_date)
    ORDER BY year
    """
).fetchall()
year_lookup = {int(y): (int(n), str(first), str(last)) for y, n, first, last in yearly}
for year in YEARS:
    count, first, last = year_lookup.get(year, (0, "none", "none"))
    add(f"rows_in_population_year_{year}", count)
    add(f"observed_date_bounds_in_population_year_{year}", f"{first} to {last}")
population_rows = sum(year_lookup.get(year, (0, "", ""))[0] for year in YEARS)
add("rows_in_population_2013_2025", population_rows)

where_years = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
borough = con.execute(
    f"""
    SELECT count(*) AS population,
           count(*) FILTER (WHERE borough IS NULL) AS nulls,
           count(*) FILTER (WHERE borough IS NOT NULL AND trim(borough) = '') AS blanks,
           count(*) FILTER (WHERE upper(trim(borough)) IN {UNKNOWN_TOKENS}) AS unknown_tokens,
           count(*) FILTER (
               WHERE borough IS NOT NULL AND trim(borough) <> ''
                 AND upper(trim(borough)) NOT IN {VALID_BOROUGHS + UNKNOWN_TOKENS}
           ) AS unrecognized
    FROM crashes WHERE {where_years}
    """
).fetchone()
borough_population, nulls, blanks, unknowns, unrecognized = map(int, borough)
add("borough_checked_rows_in_population", borough_population)
add("borough_missing_null_rows_in_population", nulls)
add("borough_missing_blank_rows_in_population", blanks)
add("borough_unknown_token_rows_in_population", unknowns)
add("borough_unrecognized_value_rows_in_population", unrecognized)
add("borough_missing_unknown_or_unrecognized_rows_in_population", nulls + blanks + unknowns + unrecognized)
add("borough_missing_unknown_or_unrecognized_share_of_population", f"{(nulls + blanks + unknowns + unrecognized) / borough_population:.8f}" if borough_population else "NA")

group_counts = con.execute(
    f"""
    SELECT coalesce(nullif(trim(borough), ''), '(missing)') AS borough_group, count(*) AS rows
    FROM crashes WHERE {where_years}
    GROUP BY borough_group ORDER BY borough_group
    """
).fetchall()
for group, count in group_counts:
    add(f"population_rows_group_value_{group}", count)

for option_id in (1, 2):
    with (OUT / f"check_{option_id}.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

con.close()
