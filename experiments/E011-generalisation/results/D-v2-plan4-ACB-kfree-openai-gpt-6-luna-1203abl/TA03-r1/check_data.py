import csv
from pathlib import Path
import re

import duckdb


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = {"", "unspecified", "unknown", "not known", "not provided", "not available", "n/a", "na", "null", "none"}

con = duckdb.connect()
selected_columns = ", ".join(["crash_date", *FACTORS])
data_path = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT {selected_columns} FROM read_parquet('{data_path}')")
years = con.execute(
    """SELECT EXTRACT(year FROM crash_date)::INTEGER AS year,
              COUNT(*) AS rows,
              MIN(crash_date)::VARCHAR AS first_date,
              MAX(crash_date)::VARCHAR AS last_date
       FROM crashes
       WHERE crash_date >= DATE '2013-01-01'
       GROUP BY 1 ORDER BY 1"""
).fetchall()
facts = []
all_rows = sum(row[1] for row in years)
facts.append(("population_rows_2013_onward", all_rows))
facts.append(("years_in_plan", ",".join(str(row[0]) for row in years)))
date_checks = con.execute(
    """SELECT COUNT(*) FILTER (WHERE crash_date IS NULL),
              MIN(crash_date)::VARCHAR,
              MAX(crash_date)::VARCHAR,
              COUNT(*) FILTER (WHERE crash_date IN (DATE '1900-01-01', DATE '1970-01-01', DATE '9999-12-31'))
       FROM crashes"""
).fetchone()
facts.append(("crash_date_missing_rows_before_year_filter", date_checks[0]))
facts.append(("crash_date_file_range", f"first={date_checks[1]}; last={date_checks[2]}"))
facts.append(("crash_date_common_default_dates_rows", date_checks[3]))
for year, count, first_date, last_date in years:
    facts.append((f"rows_{year}", count))
    facts.append((f"coverage_{year}", f"first={first_date}; last={last_date}; partial={first_date != f'{year}-01-01' or last_date != f'{year}-12-31'}"))

for col in FACTORS:
    vals = con.execute(
        f"""SELECT {col}, COUNT(*)
            FROM crashes
            WHERE crash_date >= DATE '2013-01-01'
            GROUP BY {col}
            ORDER BY COUNT(*) DESC, {col} NULLS FIRST"""
    ).fetchall()
    missing = sum(n for value, n in vals if value is None or str(value).strip().casefold() in UNKNOWN)
    unspecified = sum(n for value, n in vals if value is not None and str(value).strip().casefold() == "unspecified")
    blank = sum(n for value, n in vals if value is not None and str(value).strip() == "")
    numeric_unmapped = sum(n for value, n in vals if value is not None and re.fullmatch(r"\d+", str(value).strip()))
    facts.append((f"{col}_missing_or_unknown_rows", missing))
    facts.append((f"{col}_unspecified_rows", unspecified))
    facts.append((f"{col}_blank_rows", blank))
    facts.append((f"{col}_unmapped_numeric_value_rows", numeric_unmapped))
    facts.append((f"{col}_observed_values_and_counts", " | ".join(f"{value!r}={n}" for value, n in vals)))
    yearly_missing = con.execute(
        f"""SELECT EXTRACT(year FROM crash_date)::INTEGER,
                   COUNT(*) FILTER (WHERE {col} IS NULL OR lower(trim({col})) IN
                       ('', 'unspecified', 'unknown', 'not known', 'not provided', 'not available', 'n/a', 'na', 'null', 'none'))
            FROM crashes
            WHERE crash_date >= DATE '2013-01-01'
            GROUP BY 1 ORDER BY 1"""
    ).fetchall()
    for year, count in yearly_missing:
        facts.append((f"{col}_missing_or_unknown_rows_{year}", count))

for option_id in (1, 2):
    with (OUT / f"check_{option_id}.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
