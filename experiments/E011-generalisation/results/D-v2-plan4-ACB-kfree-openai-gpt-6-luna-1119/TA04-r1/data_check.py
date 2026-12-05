import csv
from pathlib import Path

import duckdb


DATA = Path("data/crashes.parquet")
OUT = Path("out")
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN_TOKENS = ["unknown", "unspecified", "not reported", "not known", "n/a", "na", "none", "null"]
MALFORMED_FACTOR_LABELS = ["1", "35", "36", "37", "52", "70", "80", "Illnes"]

con = duckdb.connect()
con.execute("CREATE VIEW crashes AS SELECT crash_date, " + ", ".join(FACTORS) + f" FROM read_parquet('{DATA}')")
facts = []
injury_facts = []


def add(fact, value):
    facts.append({"fact": fact, "value": value})


def add_injury(fact, value):
    injury_facts.append({"fact": fact, "value": value})


total, missing_dates, first_date, last_date = con.execute(
    "SELECT count(*), count(*) FILTER (WHERE crash_date IS NULL), min(crash_date), max(crash_date) FROM crashes"
).fetchone()
add("total_file_rows (scope context; not a crash outcome)", total)
add("rows_missing_crash_date", missing_dates)
add("earliest_crash_date", first_date)
add("latest_crash_date", last_date)

year_rows = con.execute(
    "SELECT year(crash_date) AS yr, count(*) AS n, min(crash_date), max(crash_date) "
    "FROM crashes WHERE crash_date IS NOT NULL GROUP BY yr ORDER BY yr"
).fetchall()
complete_years = []
for yr, n, min_date, max_date in year_rows:
    add(f"rows_year_{yr}", n)
    add(f"date_coverage_year_{yr}", f"{min_date} through {max_date}")
    if min_date.year == yr and min_date.month == 1 and min_date.day == 1 and max_date.year == yr and max_date.month == 12 and max_date.day == 31:
        complete_years.append(yr)

year_clause = "year(crash_date) BETWEEN ? AND ?"
start_year, end_year = min(complete_years), max(complete_years)
factor_match = " OR ".join(f"{col} = 'Driver Inattention/Distraction'" for col in FACTORS)
for col in FACTORS:
    checks = con.execute(
        f"SELECT "
        f"count(*) FILTER (WHERE {col} IS NULL), "
        f"count(*) FILTER (WHERE {col} IS NOT NULL AND trim({col}) = ''), "
        f"count(*) FILTER (WHERE lower(trim(coalesce({col}, ''))) IN ({','.join('?' for _ in UNKNOWN_TOKENS)})), "
        f"count(*) FILTER (WHERE trim(coalesce({col}, '')) = 'Unspecified'), "
        f"count(*) FILTER (WHERE trim(coalesce({col}, '')) IN ({','.join('?' for _ in MALFORMED_FACTOR_LABELS)})) "
        f"FROM crashes WHERE {year_clause}",
        UNKNOWN_TOKENS + MALFORMED_FACTOR_LABELS + [start_year, end_year],
    ).fetchone()
    for kind, count in zip(("null", "empty_string", "unknown_word", "default_Unspecified", "malformed_or_impossible_label"), checks):
        add(f"{col}_{kind}_rows_complete_years_{start_year}_{end_year}", count)

for plan_id in (1, 2):
    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(facts)

con.execute("CREATE VIEW injury_crashes AS SELECT crash_date, number_of_persons_injured, " + ", ".join(FACTORS) + f" FROM read_parquet('{DATA}')")
injury_missing = con.execute(
    f"SELECT count(*) FILTER (WHERE number_of_persons_injured IS NULL) "
    f"FROM injury_crashes WHERE {year_clause} AND ({factor_match})",
    [start_year, end_year],
).fetchone()[0]
add_injury(f"number_of_persons_injured_missing_rows_in_factor_population_years_{start_year}_{end_year}", injury_missing)
population_by_year = con.execute(
    f"SELECT year(crash_date), count(*), "
    f"count(*) FILTER (WHERE number_of_persons_injured IS NULL) "
    f"FROM injury_crashes WHERE {year_clause} AND ({factor_match}) GROUP BY 1 ORDER BY 1",
    [start_year, end_year],
).fetchall()
for yr, n, missing in population_by_year:
    add_injury(f"factor_population_rows_year_{yr}", n)
    add_injury(f"number_of_persons_injured_missing_rows_in_factor_population_year_{yr}", missing)

with (OUT / "check_3.csv").open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["fact", "value"])
    writer.writeheader()
    writer.writerows(facts + injury_facts)

print(f"Wrote plan-scoped checks for complete calendar years {start_year}-{end_year}.")
