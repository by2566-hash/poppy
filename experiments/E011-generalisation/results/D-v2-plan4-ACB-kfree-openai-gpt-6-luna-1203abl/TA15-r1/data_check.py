import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
PARQUET = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, crash_time, number_of_pedestrians_injured, number_of_pedestrians_killed FROM read_parquet('{PARQUET.as_posix()}')")

# Establish year coverage and only retain ordinary calendar years. These are
# coverage/missingness checks, not injury/death results.
year_rows = con.execute("""
    SELECT year(crash_date) AS yr, count(*) AS rows,
           min(crash_date) AS first_date, max(crash_date) AS last_date
    FROM crashes WHERE crash_date IS NOT NULL
      AND crash_date NOT IN (DATE '1900-01-01', DATE '1970-01-01')
      AND year(crash_date) BETWEEN 1901 AND year(current_date)
    GROUP BY yr ORDER BY yr
""").fetchall()
if not year_rows:
    raise RuntimeError("No usable crash_date years found")
all_years = [int(row[0]) for row in year_rows]
full_years = [int(yr) for yr, _, first, last in year_rows
              if str(first) == f"{int(yr)}-01-01" and
              str(last) == f"{int(yr)}-12-31"]

for plan_id in (1, 2):
    facts = []

    def add(fact, value):
        facts.append((fact, value))

    add("file_rows", con.execute("SELECT count(*) FROM crashes").fetchone()[0])
    add("crash_date_missing_or_sentinel_all_rows", con.execute("""
        SELECT count(*) FROM crashes WHERE crash_date IS NULL
          OR crash_date IN (DATE '1900-01-01', DATE '1970-01-01')
          OR year(crash_date) < 1901 OR year(crash_date) > year(current_date)
    """).fetchone()[0])
    add("crash_time_missing_all_rows", con.execute("SELECT count(*) FROM crashes WHERE crash_time IS NULL").fetchone()[0])
    add("usable_years_found", ",".join(map(str, all_years)))
    add("complete_calendar_years_by_observed_endpoints", ",".join(map(str, full_years)))
    add("partial_calendar_years_by_observed_endpoints", ",".join(str(yr) for yr in all_years if yr not in full_years))

    for yr, nrows, first, last in year_rows:
        add(f"year_{yr}_all_rows", nrows)
        add(f"year_{yr}_observed_date_range", f"{first} through {last}")
        add(f"year_{yr}_is_full_calendar_year", str(int(yr) in full_years).lower())

    year_clause = "(" + ",".join(map(str, all_years)) + ")"
    date_time_population = f"crash_date IS NOT NULL AND crash_time IS NOT NULL AND crash_date NOT IN (DATE '1900-01-01', DATE '1970-01-01') AND year(crash_date) BETWEEN 1901 AND year(current_date) AND year(crash_date) IN {year_clause}"
    for yr in all_years:
        add(f"year_{yr}_rows_with_usable_date_time", con.execute(
            f"SELECT count(*) FROM crashes WHERE {date_time_population} AND year(crash_date) = ?", [yr]
        ).fetchone()[0])
    add("all_years_rows_with_usable_date_time", con.execute(
        f"SELECT count(*) FROM crashes WHERE {date_time_population}"
    ).fetchone()[0])
    add("crash_date_missing_or_sentinel_before_date_filter_all_rows", con.execute("""
        SELECT count(*) FROM crashes WHERE crash_date IS NULL
          OR crash_date IN (DATE '1900-01-01', DATE '1970-01-01')
          OR year(crash_date) < 1901 OR year(crash_date) > year(current_date)
    """).fetchone()[0])
    # Missing date/time and midnight clock readings are checked before those
    # values are used for filtering/grouping. Midnight is valid; report it as
    # a possible default concentration, but do not call it invalid.
    add("crash_time_missing_or_impossible_in_rows_with_usable_year", con.execute(f"""
        SELECT count(*) FROM crashes WHERE year(crash_date) IN {year_clause}
          AND crash_time IS NULL
    """).fetchone()[0])
    add("crash_time_at_midnight_in_rows_with_usable_year", con.execute(f"""
        SELECT count(*) FROM crashes WHERE year(crash_date) IN {year_clause}
          AND crash_time = TIME '00:00:00'
    """).fetchone()[0])

    outcomes_population = f"{date_time_population}"
    for col in ("number_of_pedestrians_injured", "number_of_pedestrians_killed"):
        add(f"{col}_missing_in_rows_with_usable_date_time", con.execute(
            f"SELECT count(*) FROM crashes WHERE {outcomes_population} AND {col} IS NULL"
        ).fetchone()[0])
        for yr in all_years:
            add(f"year_{yr}_{col}_missing_in_rows_with_usable_date_time", con.execute(
                f"SELECT count(*) FROM crashes WHERE {outcomes_population} AND year(crash_date) = ? AND {col} IS NULL", [yr]
            ).fetchone()[0])

    # The final analysis will use complete calendar years only. Re-run the
    # relevant population and missing-outcome checks for that final scope.
    full_clause = "(" + ",".join(map(str, full_years)) + ")" if full_years else "(NULL)"
    full_date_time_population = f"crash_date IS NOT NULL AND crash_time IS NOT NULL AND crash_date NOT IN (DATE '1900-01-01', DATE '1970-01-01') AND year(crash_date) IN {full_clause}"
    add("final_complete_years_rows_with_usable_date_time", con.execute(
        f"SELECT count(*) FROM crashes WHERE {full_date_time_population}"
    ).fetchone()[0])
    add("crash_time_at_midnight_in_final_population", con.execute(
        f"SELECT count(*) FROM crashes WHERE {full_date_time_population} AND crash_time = TIME '00:00:00'"
    ).fetchone()[0])
    add("rows_excluded_as_partial_calendar_years", con.execute(
        f"SELECT count(*) FROM crashes WHERE year(crash_date) IN {year_clause} AND year(crash_date) NOT IN {full_clause}"
    ).fetchone()[0])
    for col in ("number_of_pedestrians_injured", "number_of_pedestrians_killed"):
        add(f"{col}_missing_in_final_year_rows_with_usable_date_time", con.execute(
            f"SELECT count(*) FROM crashes WHERE {full_date_time_population} AND {col} IS NULL"
        ).fetchone()[0])
        add(f"{col}_missing_in_final_population_if_both_outcomes_required", con.execute(
            f"SELECT count(*) FROM crashes WHERE {full_date_time_population} AND ({col} IS NULL OR number_of_pedestrians_injured IS NULL OR number_of_pedestrians_killed IS NULL)"
        ).fetchone()[0])

    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
