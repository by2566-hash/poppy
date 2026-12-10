import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = "('unspecified', 'unknown', 'not known', 'not provided', 'not available', 'n/a', 'na', 'none')"

con = duckdb.connect()
parquet_path = str(ROOT / "data" / "crashes.parquet").replace("'", "''")
factor_projection = ", ".join(["crash_date", *FACTORS])
con.execute(
    f"CREATE VIEW crashes_common AS SELECT {factor_projection} FROM read_parquet('{parquet_path}')"
)
con.execute(
    f"CREATE VIEW crashes_with_injury AS SELECT {factor_projection}, number_of_persons_injured "
    f"FROM read_parquet('{parquet_path}')"
)
date_coverage = con.execute(
    "SELECT min(crash_date), max(crash_date) FROM crashes_common WHERE crash_date >= DATE '2013-01-01'"
).fetchone()
start_date, end_date = date_coverage
speed = " OR ".join(f"lower(trim(coalesce({c}, ''))) = 'unsafe speed'" for c in FACTORS)
base = "crash_date >= DATE '2013-01-01'"


def write_check(option_id, speed_population, include_injury=False):
    facts = []
    table = "crashes_with_injury" if include_injury else "crashes_common"
    population = f"({base}) AND ({speed})" if speed_population else f"({base})"
    pop_total = con.execute(f"SELECT count(*) FROM {table} WHERE {population}").fetchone()[0]
    facts.append(("population_rows_total_2013_onward", pop_total))
    date_missing = con.execute(
        f"SELECT count(*) FROM {table} WHERE {population} AND crash_date IS NULL"
    ).fetchone()[0]
    facts.append(("crash_date_missing_in_population", date_missing))
    facts.append(("crash_date_default_or_impossible_in_population", "not applicable to DATE values within the selected year range"))
    facts.append(("coverage_first_date_2013_onward", start_date))
    facts.append(("coverage_last_date_2013_onward", end_date))
    year_rows = con.execute(
        f"SELECT year(crash_date), count(*) FROM {table} WHERE {population} GROUP BY 1 ORDER BY 1"
    ).fetchall()
    for year, count in year_rows:
        facts.append((f"population_rows_{year}", count))
    if start_date:
        facts.append(("first_year_coverage_partial", str(start_date.year != 2013 or start_date.month != 1 or start_date.day != 1)))
    if end_date:
        facts.append(("last_year_coverage_partial", str(end_date.month != 12 or end_date.day != 31)))
    for col in FACTORS:
        expr = f"lower(trim(coalesce({col}, '')))"
        missing = con.execute(
            f"SELECT count(*) FROM {table} WHERE {population} AND ({col} IS NULL OR trim({col}) = '' OR {expr} IN {UNKNOWN})"
        ).fetchone()[0]
        default_count = con.execute(
            f"SELECT count(*) FROM {table} WHERE {population} AND {expr} = 'unspecified'"
        ).fetchone()[0]
        facts.append((f"{col}_missing_or_unknown_or_default", missing))
        facts.append((f"{col}_unspecified_default", default_count))
        facts.append((f"{col}_impossible_labels", "not independently verifiable without a factor codebook"))
        by_year = con.execute(
            f"SELECT year(crash_date), "
            f"count(*) FILTER (WHERE {col} IS NULL OR trim({col}) = '' OR {expr} IN {UNKNOWN}), "
            f"count(*) FILTER (WHERE {expr} = 'unspecified') "
            f"FROM {table} WHERE {population} GROUP BY 1 ORDER BY 1"
        ).fetchall()
        for year, missing_year, default_year in by_year:
            facts.append((f"{col}_missing_or_unknown_or_default_{year}", missing_year))
            facts.append((f"{col}_unspecified_default_{year}", default_year))
    if include_injury:
        missing = con.execute(
            f"SELECT count(*) FROM {table} WHERE {population} AND number_of_persons_injured IS NULL"
        ).fetchone()[0]
        facts.append(("number_of_persons_injured_missing", missing))
    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)


write_check(1, speed_population=True)
write_check(2, speed_population=False)
write_check(3, speed_population=True, include_injury=True)
