import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
PARQUET = ROOT / "data" / "crashes.parquet"
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = (
    "UNKNOWN", "UNSPECIFIED", "NOT KNOWN", "NOT REPORTED", "OTHER",
    "N/A", "NA", "NONE", "NULL", "NOT APPLICABLE", "NO DATA", "0"
)

con = duckdb.connect()
con.execute("SET TimeZone='UTC'")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{PARQUET.as_posix()}')")

# Both initial framings use every year in the file. Only these plan columns are
# selected or checked; no fatality outcome distribution or outcome sum is read.
year_rows = con.execute("""
    SELECT year(crash_date)::INTEGER AS year, count(*)::BIGINT AS rows_in_year,
           count(*) FILTER (WHERE crash_date IS NULL)::BIGINT AS null_dates
    FROM crashes
    GROUP BY year(crash_date)
    ORDER BY year
""").fetchall()
validity = "number_of_persons_killed IS NOT NULL AND number_of_persons_killed >= 0"
truck_expr = " OR ".join(
    f"upper(trim(coalesce({column}, ''))) LIKE '%TRUCK%'"
    for column in VEHICLE_COLUMNS
)
population_by_year = con.execute(f"""
    SELECT year(crash_date)::INTEGER AS year, count(*)::BIGINT AS population_rows
    FROM crashes
    WHERE crash_date IS NOT NULL AND ({truck_expr}) AND ({validity})
    GROUP BY year(crash_date)
    ORDER BY year
""").fetchall()
population = dict(population_by_year)
all_year_rows = {row[0]: row[1] for row in year_rows if row[0] is not None}
years = sorted(all_year_rows)
start_date, end_date = con.execute(
    "SELECT min(crash_date), max(crash_date) FROM crashes"
).fetchone()

facts = []
def add(fact, value):
    facts.append((fact, value))

add("file_start_date", start_date.isoformat() if start_date else "none")
add("file_end_date", end_date.isoformat() if end_date else "none")
add("rows_with_null_crash_date", sum(row[2] for row in year_rows))
add("year_count", len(years))
for year in years:
    add(f"{year}.rows_in_year", all_year_rows[year])
    add(f"{year}.eligible_truck_crash_rows", population.get(year, 0))

for year in years:
    first_day = con.execute("SELECT make_date(?, 1, 1)", [year]).fetchone()[0]
    last_day = con.execute("SELECT make_date(?, 12, 31)", [year]).fetchone()[0]
    low, high = con.execute("""
        SELECT min(crash_date), max(crash_date) FROM crashes
        WHERE year(crash_date) = ?
    """, [year]).fetchone()
    partial = low != first_day or high != last_day
    add(f"{year}.coverage", f"{'partial' if partial else 'full'}; observed {low} through {high}")

for column in VEHICLE_COLUMNS:
    missing_count = con.execute(f"""
        SELECT count(*) FROM crashes
        WHERE crash_date IS NOT NULL
          AND ( {column} IS NULL OR trim({column}) = ''
                OR upper(trim({column})) IN ({','.join('?' for _ in UNKNOWN)}) )
    """, list(UNKNOWN)).fetchone()[0]
    unknown_word_count = con.execute(f"""
        SELECT count(*) FROM crashes
        WHERE crash_date IS NOT NULL AND {column} IS NOT NULL
          AND (trim({column}) = '' OR upper(trim({column})) IN ({','.join('?' for _ in UNKNOWN)}))
    """, list(UNKNOWN)).fetchone()[0]
    add(f"{column}.missing_or_placeholder_rows_before_truck_filter", missing_count)
    add(f"{column}.placeholder_rows_before_truck_filter", unknown_word_count)

killed_missing_or_impossible = con.execute("""
    SELECT count(*) FROM crashes
    WHERE crash_date IS NOT NULL
      AND (number_of_persons_killed IS NULL OR number_of_persons_killed < 0)
""").fetchone()[0]
add("number_of_persons_killed.missing_or_impossible_rows_before_outcome_filter", killed_missing_or_impossible)

for plan_id in (1, 2):
    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
