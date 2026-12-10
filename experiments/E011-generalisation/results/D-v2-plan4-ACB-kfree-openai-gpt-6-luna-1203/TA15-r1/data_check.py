import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
PARQUET = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"

con = duckdb.connect()
parquet_path = str(PARQUET).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{parquet_path}')")

# The plans use all available years, while allowing a partial first or last
# calendar year to be removed after inspecting the file's observed date span.
year_rows = con.execute(
    """
    SELECT year(crash_date) AS year,
           count(*) AS crash_rows,
           min(crash_date) AS first_date,
           max(crash_date) AS last_date
    FROM crashes
    WHERE crash_date IS NOT NULL
    GROUP BY year
    ORDER BY year
    """
).fetchall()
valid_years = [row[0] for row in year_rows]
if valid_years:
    first_year, last_year = valid_years[0], valid_years[-1]
    included_years = [
        year for year, _, first_date, last_date in year_rows
        if not (
            (year == first_year and str(first_date) > f"{year}-01-01")
            or (year == last_year and str(last_date) < f"{year}-12-31")
        )
    ]
else:
    included_years = []

def year_predicate():
    if not included_years:
        return "FALSE", []
    return "year(crash_date) IN (" + ",".join("?" for _ in included_years) + ")", included_years

pred, params = year_predicate()
facts = []

facts.append(("crash_date_null_rows_file_wide_unassignable_to_year", con.execute(
    "SELECT count(*) FROM crashes WHERE crash_date IS NULL"
).fetchone()[0]))
facts.append(("calendar_years_observed", ",".join(str(y) for y in valid_years)))
facts.append(("calendar_years_included_by_edge_coverage_rule", ",".join(str(y) for y in included_years)))

for year, rows, first_date, last_date in year_rows:
    edge = year in (valid_years[0], valid_years[-1]) if valid_years else False
    partial = edge and (
        str(first_date) > f"{year}-01-01" or str(last_date) < f"{year}-12-31"
    )
    facts.extend([
        (f"year_{year}_crash_rows_before_filters", rows),
        (f"year_{year}_observed_first_date", str(first_date)),
        (f"year_{year}_observed_last_date", str(last_date)),
        (f"year_{year}_partial_edge_year_by_observed_date_span", str(bool(partial)).lower()),
    ])

rows_in_years = con.execute(
    f"SELECT count(*) FROM crashes WHERE {pred}", params
).fetchone()[0]
time_null = con.execute(
    f"SELECT count(*) FROM crashes WHERE {pred} AND crash_time IS NULL", params
).fetchone()[0]
ped_missing = con.execute(
    f"""
    SELECT count(*) FILTER (WHERE number_of_pedestrians_injured IS NULL),
           count(*) FILTER (WHERE number_of_pedestrians_killed IS NULL)
    FROM crashes WHERE {pred}
    """,
    params,
).fetchone()
midnight = con.execute(
    f"SELECT count(*) FROM crashes WHERE {pred} AND crash_time = TIME '00:00:00'", params
).fetchone()[0]

facts.extend([
    ("included_years_rows_before_time_or_outcome_filters", rows_in_years),
    ("included_years_crash_time_null_rows_before_time_filter", time_null),
    ("included_years_crash_time_midnight_rows_valid_clock_time_retained", midnight),
    ("included_years_pedestrians_injured_null_rows_before_outcome_filter", ped_missing[0]),
    ("included_years_pedestrians_killed_null_rows_before_outcome_filter", ped_missing[1]),
    ("crash_time_storage_type_and_impossible_value_check", "Parquet TIME type: non-NULL values are valid clock times; only NULL can be missing/impossible"),
    ("outcome_storage_type_and_impossible_value_check", "Parquet numeric outcome columns: NULL is the only missing representation detectable from typed columns; no default value was treated as missing"),
    ("crash_date_storage_type_and_impossible_value_check", "Parquet DATE type: non-NULL values are valid dates; only NULL can be missing/impossible"),
])

eligible_by_year = con.execute(
    f"""
    SELECT year(crash_date) AS year, count(*) AS eligible_rows
    FROM crashes
    WHERE {pred}
      AND crash_time IS NOT NULL
      AND number_of_pedestrians_injured IS NOT NULL
      AND number_of_pedestrians_killed IS NOT NULL
    GROUP BY year
    ORDER BY year
    """,
    params,
).fetchall()
eligible_map = dict(eligible_by_year)
for year in included_years:
    facts.append((f"year_{year}_rows_after_time_and_outcome_missing_filters", eligible_map.get(year, 0)))

for option_id in (1, 2):
    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

print(f"Observed years: {valid_years}")
print(f"Included full-coverage edge-rule years: {included_years}")
print(f"Wrote check_1.csv and check_2.csv with {len(facts)} facts each")
