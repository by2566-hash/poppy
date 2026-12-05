import calendar
from pathlib import Path

import duckdb
import pandas as pd


DATA = Path(__file__).resolve().parents[1] / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent / "check_1.csv"
con = duckdb.connect()
source = str(DATA).replace("'", "''")
facts = []


def add(fact, value):
    facts.append({"fact": fact, "value": str(value)})


population_count = con.execute(
    f"SELECT count(*) FROM read_parquet('{source}') "
    "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
).fetchone()[0]
add("population_rows_2013_2025", population_count)

year_rows = con.execute(
    f"SELECT year(crash_date) AS year, count(*) AS rows, min(crash_date), max(crash_date) "
    f"FROM read_parquet('{source}') WHERE crash_date >= DATE '2013-01-01' "
    "AND crash_date < DATE '2026-01-01' GROUP BY year ORDER BY year"
).fetchall()
for year in range(2013, 2026):
    row = next((r for r in year_rows if r[0] == year), None)
    count = row[1] if row else 0
    add(f"rows_in_{year}", count)
    if row:
        first, last = row[2], row[3]
        final_day = calendar.monthrange(year, 12)[1]
        partial = first != pd.Timestamp(year, 1, 1).date() or last != pd.Timestamp(year, 12, final_day).date()
        add(f"date_span_in_{year}", f"{first} through {last}; {'partial calendar-year date span' if partial else 'covers full calendar-year date span'}")
    else:
        add(f"date_span_in_{year}", "no dated rows")

missing = con.execute(
    f"SELECT count(*) FROM read_parquet('{source}') WHERE crash_date IS NULL"
).fetchone()[0]
add("crash_date_missing_rows_in_source_before_year_filter", missing)

defaults = ["0001-01-01", "1900-01-01", "1970-01-01", "1970-01-02", "2000-01-01"]
default_rows = con.execute(
    f"SELECT cast(crash_date AS VARCHAR), count(*) FROM read_parquet('{source}') "
    "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' "
    "AND cast(crash_date AS VARCHAR) IN (" + ",".join(f"'{d}'" for d in defaults) + ") "
    "GROUP BY crash_date ORDER BY crash_date"
).fetchall()
add("date_default_values_checked_in_plan_years", ", ".join(defaults))
add("rows_at_checked_date_defaults_in_plan_years", "; ".join(f"{d}: {n}" for d, n in default_rows) or "none")
add("impossible_crash_date_values", "not representable in the DATE column type")

pd.DataFrame(facts).to_csv(OUT, index=False)
