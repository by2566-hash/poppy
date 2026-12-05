from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent

con = duckdb.connect()
data_path_sql = str(DATA).replace("'", "''")
con.execute(
    f"""
    CREATE TEMP VIEW plan_rows AS
    SELECT crash_date, latitude, longitude
    FROM read_parquet('{data_path_sql}')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    """
)

years = con.execute(
    """
    SELECT year(crash_date) AS year,
           count(*) AS rows,
           min(crash_date) AS first_date,
           max(crash_date) AS last_date
    FROM plan_rows
    GROUP BY year
    ORDER BY year
    """
).fetchdf()
all_rows = int(con.execute("SELECT count(*) FROM plan_rows").fetchone()[0])
facts = [("population_rows_2013_2025", all_rows)]

for row in years.itertuples(index=False):
    year = int(row.year)
    first = pd.Timestamp(row.first_date).date()
    last = pd.Timestamp(row.last_date).date()
    complete_boundary_span = (
        first.isoformat() == f"{year}-01-01"
        and last.isoformat() == f"{year}-12-31"
    )
    facts.extend(
        [
            (f"population_rows_{year}", int(row.rows)),
            (f"crash_date_first_observed_{year}", first.isoformat()),
            (f"crash_date_last_observed_{year}", last.isoformat()),
            (f"crash_date_spans_full_calendar_boundaries_{year}", complete_boundary_span),
        ]
    )

checks = con.execute(
    """
    SELECT
      count(*) FILTER (WHERE latitude IS NULL) AS latitude_null,
      count(*) FILTER (WHERE longitude IS NULL) AS longitude_null,
      count(*) FILTER (WHERE lower(trim(CAST(latitude AS VARCHAR))) IN
        ('', 'unknown', 'unk', 'n/a', 'na', 'null', 'none', 'missing')) AS latitude_text_missing,
      count(*) FILTER (WHERE lower(trim(CAST(longitude AS VARCHAR))) IN
        ('', 'unknown', 'unk', 'n/a', 'na', 'null', 'none', 'missing')) AS longitude_text_missing,
      count(*) FILTER (WHERE latitude IS NOT NULL AND
        (try_cast(latitude AS DOUBLE) < -90 OR try_cast(latitude AS DOUBLE) > 90)) AS latitude_outside_physical_range,
      count(*) FILTER (WHERE longitude IS NOT NULL AND
        (try_cast(longitude AS DOUBLE) < -180 OR try_cast(longitude AS DOUBLE) > 180)) AS longitude_outside_physical_range,
      count(*) FILTER (WHERE latitude = 0) AS latitude_zero_default,
      count(*) FILTER (WHERE longitude = 0) AS longitude_zero_default
    FROM plan_rows
    """
).fetchone()
check_names = [
    "latitude_null_rows",
    "longitude_null_rows",
    "latitude_text_missing_rows",
    "longitude_text_missing_rows",
    "latitude_outside_physical_range_rows",
    "longitude_outside_physical_range_rows",
    "latitude_zero_rows",
    "longitude_zero_rows",
]
facts.extend((name, int(value)) for name, value in zip(check_names, checks))

pd.DataFrame(facts, columns=["fact", "value"]).to_csv(OUT / "check_1.csv", index=False)
