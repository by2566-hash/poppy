import csv
import json
from pathlib import Path

import duckdb


OUT = Path("out")
YEARS = range(2013, 2026)
UNKNOWN = ("", "unknown", "unspecified", "not specified", "not reported", "not stated", "n/a", "na", "none", "null", "undetermined")
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]


def save_facts(plan_id, facts):
    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)


def year_facts(con):
    facts = []
    date_nulls = con.execute(
        "SELECT count(*) FROM read_parquet('data/crashes.parquet') WHERE crash_date IS NULL"
    ).fetchone()[0]
    facts.append(("rows_with_missing_crash_date_in_file", date_nulls))
    dated = con.execute(
        """SELECT count(*) FROM read_parquet('data/crashes.parquet')
           WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"""
    ).fetchone()[0]
    facts.append(("rows_in_population_2013_2025", dated))
    rows = con.execute(
        """SELECT year(crash_date) AS yr, count(*) AS n, min(crash_date) AS first_date,
                  max(crash_date) AS last_date
           FROM read_parquet('data/crashes.parquet')
           WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
           GROUP BY yr ORDER BY yr"""
    ).fetchall()
    by_year = {r[0]: r[1] for r in rows}
    for year in YEARS:
        row = next((r for r in rows if r[0] == year), None)
        if row:
            facts.append((f"rows_year_{year}", row[1]))
            facts.append((f"observed_date_coverage_year_{year}", f"{row[2]} through {row[3]}"))
            start = f"{year}-01-01"
            end = f"{year}-12-31"
            facts.append((f"year_{year}_observed_endpoints_cover_calendar_year", str(str(row[2]) == start and str(row[3]) == end).lower()))
        else:
            facts.append((f"rows_year_{year}", 0))
            facts.append((f"observed_date_coverage_year_{year}", "no rows"))
            facts.append((f"year_{year}_observed_endpoints_cover_calendar_year", "false"))
    return facts, by_year


def main():
    con = duckdb.connect()
    f1, by_year = year_facts(con)
    save_facts(1, f1)

    f2, _ = year_facts(con)
    population = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
    for col in FACTORS:
        escaped = col
        expression = f"lower(trim(coalesce({escaped}, '')))"
        nullish = ", ".join("'" + x.replace("'", "''") + "'" for x in UNKNOWN)
        missing = con.execute(
            f"SELECT count(*) FROM read_parquet('data/crashes.parquet') WHERE {population} AND {expression} IN ({nullish})"
        ).fetchone()[0]
        default = con.execute(
            f"SELECT count(*) FROM read_parquet('data/crashes.parquet') WHERE {population} AND {expression} = 'unspecified'"
        ).fetchone()[0]
        f2.append((f"{col}_missing_or_unknown_rows_in_year_population", missing))
        f2.append((f"{col}_default_unspecified_rows_in_year_population", default))
        f2.append((f"{col}_nonempty_values_not_checked_for_impossibility", "factor is free-text categorical; data description supplies no closed valid-value list"))
    save_facts(2, f2)


if __name__ == "__main__":
    main()
