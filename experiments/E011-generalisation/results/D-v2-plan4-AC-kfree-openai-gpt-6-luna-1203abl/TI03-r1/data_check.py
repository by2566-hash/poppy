import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
DATA = (ROOT / "data" / "crashes.parquet").as_posix()
FACTOR_COLUMNS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
START = "2013-01-01"
END = "2026-01-01"
UNKNOWN = (
    "", "unspecified", "unknown", "not reported", "not provided", "n/a", "na", "null", "none", "-"
)


def quoted(identifier):
    return '"' + identifier.replace('"', '""') + '"'


con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{DATA.replace(chr(39), chr(39) * 2)}')")
facts = []


def add(fact, value):
    facts.append((fact, value))


# Population size and calendar-year coverage; no outcome columns are queried.
total = con.execute(
    "SELECT count(*) FROM crashes WHERE crash_date >= ? AND crash_date < ?", [START, END]
).fetchone()[0]
add("population_rows_2013_2025", total)
year_rows = con.execute(
    """SELECT year(crash_date) AS yr, count(*) AS n, min(crash_date) AS first_date,
              max(crash_date) AS last_date
       FROM crashes WHERE crash_date >= ? AND crash_date < ?
       GROUP BY yr ORDER BY yr""",
    [START, END],
).fetchall()
observed_years = set()
for yr, n, first_date, last_date in year_rows:
    observed_years.add(yr)
    add(f"year_{yr}_population_rows", n)
    add(f"year_{yr}_observed_date_range", f"{first_date} to {last_date}")
for yr in range(2013, 2026):
    if yr not in observed_years:
        add(f"year_{yr}_population_rows", 0)
        add(f"year_{yr}_observed_date_range", "no rows")

# Missing dates cannot be assigned to a plan year and would fail its date filter.
add("crash_date_missing_unassignable_to_plan_year", con.execute(
    "SELECT count(*) FROM crashes WHERE crash_date IS NULL"
).fetchone()[0])

# Factor fields are checked before proxy classification on every crash in the plan years.
for col in FACTOR_COLUMNS:
    qcol = quoted(col)
    norm = f"lower(trim(CAST({qcol} AS VARCHAR)))"
    in_years = f"crash_date >= DATE '{START}' AND crash_date < DATE '{END}'"
    missing_count = con.execute(
        f"SELECT count(*) FROM crashes WHERE {in_years} AND "
        f"({qcol} IS NULL OR {norm} IN ({','.join(repr(x) for x in UNKNOWN)}))"
    ).fetchone()[0]
    add(f"{col}_missing_or_unknown_rows_in_plan_years", missing_count)
    unspecified_count = con.execute(
        f"SELECT count(*) FROM crashes WHERE {in_years} AND {norm} = 'unspecified'"
    ).fetchone()[0]
    add(f"{col}_default_unspecified_rows_in_plan_years", unspecified_count)
    numeric_label_count = con.execute(
        f"SELECT count(*) FROM crashes WHERE {in_years} AND {norm} NOT IN "
        f"({','.join(repr(x) for x in UNKNOWN)}) AND try_cast({norm} AS INTEGER) IS NOT NULL"
    ).fetchone()[0]
    add(f"{col}_impossible_numeric_factor_rows_in_plan_years", numeric_label_count)
    values = con.execute(
        f"SELECT CAST({qcol} AS VARCHAR) AS value, count(*) AS n FROM crashes "
        f"WHERE {in_years} GROUP BY value ORDER BY n DESC, value"
    ).fetchall()
    for value, n in values:
        label = "NULL" if value is None else repr(value)
        add(f"{col}_value_count_{label}", n)

for option_id in (1, 2):
    with (ROOT / "out" / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
