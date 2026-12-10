import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = ("UNKNOWN", "UNK", "UNSPECIFIED", "NOT SPECIFIED", "N/A", "NA", "NULL", "NONE", "?")


def query(con, sql):
    return con.execute(sql).fetchall()


def save_facts(path, facts):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)


con = duckdb.connect()
con.execute("SET threads=4")
path_sql = str(DATA).replace("'", "''")
facts = []

# Date coverage and the plan's dated-record population, without applying the bus filter.
total, no_date = query(
    con,
    f"SELECT count(*), count(*) FILTER (WHERE crash_date IS NULL) FROM read_parquet('{path_sql}')",
)[0]
facts.append(("rows_in_file", total))
facts.append(("rows_missing_crash_date_excluded_from_yearly_population", no_date))
per_year = query(
    con,
    f"""SELECT year(crash_date) AS year, count(*) AS rows,
               min(crash_date) AS first_date, max(crash_date) AS last_date
        FROM read_parquet('{path_sql}') WHERE crash_date IS NOT NULL
        GROUP BY year ORDER BY year""",
)
for year, rows, first_date, last_date in per_year:
    facts.append((f"rows_in_year_{year}", rows))
    facts.append((f"date_coverage_in_year_{year}", f"{first_date} through {last_date}"))
    facts.append((f"year_{year}_is_partial_by_observed_date_range", str(first_date.year != year or last_date.year != year or first_date.month != 1 or first_date.day != 1 or last_date.month != 12 or last_date.day != 31).lower()))

# Type-field quality checks are on the final planned complete years, before the
# numerator's bus filter. Later vehicle slots can legitimately be NULL when a
# crash involved fewer vehicles, so they are disclosed rather than filtered.
YEAR_FILTER = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
quality_rows = query(
    con,
    f"SELECT count(*) FROM read_parquet('{path_sql}') WHERE {YEAR_FILTER}",
)[0][0]
facts.append(("rows_in_final_complete_years_2013_2025_before_bus_filter", quality_rows))
for col in VEHICLE_COLUMNS:
    nulls, blanks, unknowns, zeroes, dashes = query(
        con,
        f"""SELECT
              count(*) FILTER (WHERE {col} IS NULL),
              count(*) FILTER (WHERE {col} IS NOT NULL AND trim({col}) = ''),
              count(*) FILTER (WHERE upper(trim(coalesce({col}, ''))) IN {UNKNOWN}),
              count(*) FILTER (WHERE trim(coalesce({col}, '')) = '0'),
              count(*) FILTER (WHERE trim(coalesce({col}, '')) = '-')
            FROM read_parquet('{path_sql}') WHERE {YEAR_FILTER}""",
    )[0]
    facts.append((f"{col}_null_rows", nulls))
    facts.append((f"{col}_blank_rows", blanks))
    facts.append((f"{col}_unknown_sentinel_rows", unknowns))
    facts.append((f"{col}_zero_default_rows", zeroes))
    facts.append((f"{col}_dash_sentinel_rows", dashes))
    facts.append((f"{col}_rows_missing_unknown_or_default", nulls + blanks + unknowns + zeroes + dashes))

no_usable_type = query(
    con,
    f"""SELECT count(*) FROM read_parquet('{path_sql}')
        WHERE {YEAR_FILTER}
          AND NOT ({' OR '.join(f"(trim(coalesce({c}, '')) <> '' AND upper(trim({c})) NOT IN {UNKNOWN} AND trim({c}) NOT IN ('0', '-'))" for c in VEHICLE_COLUMNS)})""",
)[0][0]
facts.append(("rows_with_no_usable_vehicle_type_in_slots_1_to_5", no_usable_type))
facts.append(("vehicle_type_code_impossible_values_check", "No controlled vehicle-type code list is supplied; arbitrary free-text labels cannot be validated as impossible beyond the listed missing/unknown/default sentinels."))

# These are classification labels, not crash outcomes; enumerate the values that
# the plan's BUS text rule would match so the definition can be assessed.
for col in VEHICLE_COLUMNS:
    matches = query(
        con,
        f"""SELECT trim({col}) AS code, count(*) AS rows
            FROM read_parquet('{path_sql}')
            WHERE {YEAR_FILTER} AND {col} IS NOT NULL
              AND contains(upper(trim({col})), 'BUS')
            GROUP BY trim({col}) ORDER BY rows DESC, code""",
    )
    for code, rows in matches:
        facts.append((f"{col}_BUS_matching_code_{code}", rows))

for option_id in (1, 2):
    save_facts(OUT / f"check_{option_id}.csv", facts)
