from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
OUT.mkdir(exist_ok=True)

plans = {
    1: ("number_of_pedestrians_injured",),
    2: ("number_of_pedestrians_killed",),
}
FIRST_YEAR = 2013
LAST_YEAR = 2025
con = duckdb.connect()
source = f"read_parquet('{DATA.as_posix()}')"

for option_id, (outcome_column,) in plans.items():
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": value})

    coverage = con.execute(
        f"""
        SELECT YEAR(crash_date) AS year,
               MIN(crash_date) AS first_observed_date,
               MAX(crash_date) AS last_observed_date
        FROM {source}
        WHERE crash_date IS NOT NULL
        GROUP BY YEAR(crash_date)
        ORDER BY year
        """
    ).fetchdf()
    coverage_ranges = {}
    for row in coverage.itertuples(index=False):
        year = int(row.year)
        first = pd.Timestamp(row.first_observed_date).date()
        last = pd.Timestamp(row.last_observed_date).date()
        start = pd.Timestamp(year=year, month=1, day=1).date()
        end = pd.Timestamp(year=year, month=12, day=31).date()
        coverage_ranges[year] = (first, last, first != start or last != end)

    overall = con.execute(
        f"""
        SELECT
          COUNT(*) AS candidate_rows,
          COUNT(*) FILTER (WHERE crash_time IS NULL) AS null_crash_time,
          COUNT(*) FILTER (WHERE crash_date IS NOT NULL AND crash_time IS NOT NULL) AS eligible_rows,
          COUNT(*) FILTER (WHERE crash_date IN (DATE '0001-01-01', DATE '1900-01-01', DATE '1970-01-01', DATE '9999-12-31')) AS sentinel_date_rows,
          COUNT(*) FILTER (WHERE crash_time = TIME '00:00:00') AS midnight_time_rows,
          COUNT(*) FILTER (WHERE crash_time IS NOT NULL AND {outcome_column} IS NULL) AS missing_outcome_rows
        FROM {source}
        WHERE YEAR(crash_date) BETWEEN {FIRST_YEAR} AND {LAST_YEAR}
        """
    ).fetchone()
    names = ["candidate_rows", "null_crash_time", "eligible_rows", "sentinel_date_rows", "midnight_time_rows", "missing_outcome_rows"]
    overall = dict(zip(names, overall))
    add("final plan years", f"{FIRST_YEAR}-{LAST_YEAR}, complete calendar years")
    null_dates = con.execute(f"SELECT COUNT(*) FROM {source} WHERE crash_date IS NULL").fetchone()[0]
    add("source rows with missing crash_date (cannot be assigned to a year)", int(null_dates))
    add("candidate rows in final plan years (rows with a date in range)", overall["candidate_rows"])
    add("rows excluded for missing crash_time in final plan years", overall["null_crash_time"])
    add("eligible population rows (nonmissing crash_date and crash_time)", overall["eligible_rows"])
    add("crash_date missing within eligible population", 0)
    add("crash_time missing within eligible population", 0)
    add("candidate sentinel crash_date rows in final plan years (0001-01-01, 1900-01-01, 1970-01-01, 9999-12-31)", overall["sentinel_date_rows"])
    add("eligible rows with crash_time at 00:00:00 (possible default as well as real midnight crashes)", overall["midnight_time_rows"])
    add(f"eligible rows with missing {outcome_column}", overall["missing_outcome_rows"])
    add("crash_date physical type; impossible dates cannot be represented", "DATE")
    add("crash_time physical type; impossible times cannot be represented", "TIME")
    add("string-only missing forms (empty string/unknown word) in crash_date or crash_time", "not applicable: source columns are typed DATE/TIME")

    annual = con.execute(
        f"""
        SELECT YEAR(crash_date) AS year,
               COUNT(*) FILTER (WHERE crash_time IS NOT NULL) AS eligible_rows,
               COUNT(*) FILTER (WHERE crash_time IS NULL) AS rows_missing_time,
               MIN(crash_date) AS first_observed_date,
               MAX(crash_date) AS last_observed_date,
               COUNT(*) FILTER (WHERE crash_time IS NOT NULL AND {outcome_column} IS NULL) AS missing_outcome_rows
        FROM {source}
        WHERE YEAR(crash_date) BETWEEN {FIRST_YEAR} AND {LAST_YEAR}
        GROUP BY YEAR(crash_date)
        ORDER BY year
        """
    ).fetchdf()
    for row in annual.itertuples(index=False):
        year = int(row.year)
        first = pd.Timestamp(row.first_observed_date).date()
        last = pd.Timestamp(row.last_observed_date).date()
        _, _, edge_partial = coverage_ranges[year]
        add(f"{year}: eligible rows (valid date and time)", int(row.eligible_rows))
        add(f"{year}: rows missing crash_time and excluded", int(row.rows_missing_time))
        add(f"{year}: observed date range among rows with a date", f"{first} through {last}")
        add(f"{year}: calendar year appears partial based on observed endpoints", bool(edge_partial))
        add(f"{year}: eligible rows with missing {outcome_column}", int(row.missing_outcome_rows))

    for year in (2012, 2026):
        if year in coverage_ranges:
            first, last, edge_partial = coverage_ranges[year]
            edge_counts = con.execute(
                f"""
                SELECT COUNT(*) FILTER (WHERE crash_time IS NOT NULL) AS eligible_rows,
                       COUNT(*) FILTER (WHERE crash_time IS NULL) AS missing_time_rows
                FROM {source}
                WHERE YEAR(crash_date) = {year}
                """
            ).fetchone()
            add(f"{year}: observed date range (used to assess edge-year completeness)", f"{first} through {last}")
            add(f"{year}: calendar year appears partial based on observed endpoints", bool(edge_partial))
            add(f"{year}: rows with usable date and time (excluded as partial-year coverage)", int(edge_counts[0]))
            add(f"{year}: rows missing time", int(edge_counts[1]))

    pd.DataFrame(facts).to_csv(OUT / f"check_{option_id}.csv", index=False)

con.close()
