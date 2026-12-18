import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]

con = duckdb.connect()
data_sql_path = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{data_sql_path}')")

# The initial plans cover every year in the file. These checks use only the
# planned date grouping and the five planned alcohol-factor filter columns.
all_year_rows = con.execute(
    """
    SELECT year(crash_date) AS year, count(*) AS rows,
           min(crash_date) AS first_date, max(crash_date) AS last_date
    FROM crashes
    GROUP BY year(crash_date)
    ORDER BY year
    """
).fetchall()
overall = con.execute(
    "SELECT count(*) AS rows, min(crash_date), max(crash_date), "
    "count(*) FILTER (WHERE crash_date IS NULL OR crash_date < DATE '1900-01-01' "
    "OR crash_date > current_date OR crash_date IN (DATE '1900-01-01', DATE '1970-01-01')) "
    "AS bad_date FROM crashes"
).fetchone()

factor_counts = {}
for col in FACTORS:
    factor_counts[col] = con.execute(
        f"""
        SELECT count(*) FILTER (
            WHERE {col} IS NULL
               OR trim({col}) = ''
               OR lower(trim({col})) IN (
                   'unspecified', 'unknown', 'not known', 'not reported',
                   'n/a', 'na', 'none', 'null', '-', '0'
               )
        )
        FROM crashes
        WHERE year(crash_date) BETWEEN 2013 AND 2025
        """
    ).fetchone()[0]

# The file-wide first and last calendar years are treated as partial unless
# observations span the entire calendar year. No outcome columns are read.
min_year = all_year_rows[0][0]
max_year = all_year_rows[-1][0]
partial_years = []
for y, n, first_date, last_date in all_year_rows:
    partial_reasons = []
    if y == min_year and str(first_date) > f"{y}-01-01":
        partial_reasons.append(f"starts {first_date}")
    if y == max_year and str(last_date) < f"{y}-12-31":
        partial_reasons.append(f"ends {last_date}")
    if partial_reasons:
        partial_years.append(f"{y} ({'; '.join(partial_reasons)})")

plan_year_rows = [row for row in all_year_rows if 2013 <= row[0] <= 2025]
plan_total = sum(row[1] for row in plan_year_rows)
plan_bad_dates = con.execute(
    """SELECT count(*) FROM crashes WHERE year(crash_date) BETWEEN 2013 AND 2025
       AND (crash_date IS NULL OR crash_date < DATE '1900-01-01' OR crash_date > current_date
            OR crash_date IN (DATE '1900-01-01', DATE '1970-01-01'))"""
).fetchone()[0]

facts = [
    ("total crash rows in final plan years", plan_total),
    ("final plan year range", "2013-2025"),
    ("file first crash_date", overall[1]),
    ("file last crash_date", overall[2]),
    ("crash_date rows missing, impossible (<1900 or after current date), or at date defaults 1900-01-01/1970-01-01 in final plan years", plan_bad_dates),
    ("partial boundary years (based on observed first/last date within the boundary year)", "; ".join(partial_years) if partial_years else "none detected"),
]
for y, n, first_date, last_date in plan_year_rows:
    facts.append((f"crash rows in {y}", n))
    facts.append((f"observed crash_date span in {y}", f"{first_date} through {last_date}"))
for col, n in factor_counts.items():
    facts.append((f"{col} rows missing/unknown/default (NULL, blank, Unspecified/Unknown/other listed sentinel)", n))

for option_id in (1, 2):
    with (OUT / f"check_{option_id}.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

print(f"Checked {plan_total} crash rows across final plan years 2013-2025; file spans {min_year}-{max_year}")
print("Partial boundary years:", "; ".join(partial_years) if partial_years else "none detected")
