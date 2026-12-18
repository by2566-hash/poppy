from pathlib import Path
import csv
import duckdb

DATA = Path(__file__).resolve().parents[1] / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = "('unknown', 'unspecified', 'not known', 'not reported', 'not applicable', 'n/a', 'na')"
db = duckdb.connect()
db.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{str(DATA).replace(chr(39), chr(39) * 2)}')")
population = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
rows = []

def add(fact, value):
    rows.append((fact, str(value)))

year_data = db.execute(f"""
    SELECT year(crash_date)::INTEGER AS year, count(*) AS rows,
           min(crash_date) AS first_date, max(crash_date) AS last_date
    FROM crashes WHERE crash_date >= DATE '2013-01-01'
    GROUP BY year ORDER BY year
""").fetchall()
add("Rows in year-coverage audit with non-null crash_date in calendar years 2013 onward", sum(r[1] for r in year_data))
add("Final-plan population rows with non-null crash_date in calendar years 2013-2025", db.execute(f"SELECT count(*) FROM crashes WHERE {population}").fetchone()[0])
for year, count, first_date, last_date in year_data:
    add(f"Rows in year-coverage audit for {year}", count)
    add(f"Observed date range in {year}", f"{first_date} through {last_date}")
    partial = first_date.year != year or first_date.month != 1 or first_date.day != 1 or last_date.year != year or last_date.month != 12 or last_date.day != 31
    add(f"Year {year} appears partial by observed date coverage", "yes" if partial else "no")

missing_dates = db.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
add("Rows with missing crash_date (cannot assign to a plan year)", missing_dates)

for col in FACTORS:
    qcol = '"' + col + '"'
    expr = f"lower(trim(coalesce(cast({qcol} AS VARCHAR), '')))"
    missing_expr = f"({qcol} IS NULL OR trim(cast({qcol} AS VARCHAR)) = '' OR {expr} IN {UNKNOWN})"
    n = db.execute(f"SELECT count(*) FROM crashes WHERE {population} AND {missing_expr}").fetchone()[0]
    add(f"{col}: missing/unknown/default-coded values among dated 2013-2025 rows", n)
    # The official factor label strings are checked for definition coverage only;
    # no counts of the speed-related label are produced in this data-quality step.
    labels = db.execute(f"""
        SELECT DISTINCT trim(cast({qcol} AS VARCHAR))
        FROM crashes WHERE {population} AND lower(trim(cast({qcol} AS VARCHAR))) IN ('speeding', 'unsafe speed')
        ORDER BY 1
    """).fetchall()
    add(f"{col}: target labels present in dated 2013-2025 rows", ", ".join(r[0] for r in labels) if labels else "none")

all_factor_missing = " AND ".join(
    f"(contributing_factor_vehicle_{i} IS NULL OR trim(cast(contributing_factor_vehicle_{i} AS VARCHAR)) = '' OR lower(trim(cast(contributing_factor_vehicle_{i} AS VARCHAR))) IN {UNKNOWN})"
    for i in range(1, 6)
)
all_missing_rows = db.execute(f"SELECT count(*) FROM crashes WHERE {population} AND {all_factor_missing}").fetchone()[0]
add("Rows with all five factor slots missing/unknown/default-coded among dated 2013-2025 rows", all_missing_rows)
for year, *_ in year_data:
    if year > 2025:
        continue
    n = db.execute(f"SELECT count(*) FROM crashes WHERE year(crash_date) = {year} AND {all_factor_missing}").fetchone()[0]
    add(f"Rows with all five factor slots missing/unknown/default-coded in {year}", n)

with (OUT / "check_1.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(rows)
with (OUT / "check_2.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(rows)
