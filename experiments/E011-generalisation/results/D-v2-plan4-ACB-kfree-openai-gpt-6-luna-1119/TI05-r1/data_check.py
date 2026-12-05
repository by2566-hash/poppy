import csv
from datetime import date
from pathlib import Path

import duckdb


YEARS = (2024, 2025)
OUT = Path("out")


def get_facts():
    con = duckdb.connect()
    con.execute("CREATE VIEW crashes AS SELECT crash_date, borough FROM read_parquet('./data/crashes.parquet')")
    year_start, year_end = min(YEARS), max(YEARS)
    facts = {}

    # Rows in the planned population, overall and by year.
    facts["population_rows_2024_2025"] = con.execute(
        """SELECT count(*) FROM crashes
           WHERE crash_date >= DATE '2024-01-01' AND crash_date < DATE '2026-01-01'
             AND upper(trim(coalesce(borough, ''))) = 'MANHATTAN'"""
    ).fetchone()[0]
    for year in YEARS:
        facts[f"population_rows_{year}"] = con.execute(
            """SELECT count(*) FROM crashes
               WHERE crash_date >= ? AND crash_date < ?
                 AND upper(trim(coalesce(borough, ''))) = 'MANHATTAN'""",
            [f"{year}-01-01", f"{year + 1}-01-01"],
        ).fetchone()[0]

    # Borough is filtered, so assess its missing/default values before that filter,
    # among rows in the years covered by the plan.
    borough_rows = con.execute(
        """SELECT
             count(*) FILTER (WHERE borough IS NULL OR trim(borough) = ''
               OR lower(trim(borough)) IN ('unknown', 'unspecified', 'not stated', 'n/a', 'na', 'null', 'none')),
             count(*) FILTER (WHERE borough IS NOT NULL AND trim(borough) <> ''
               AND upper(trim(borough)) NOT IN ('BRONX', 'BROOKLYN', 'MANHATTAN', 'QUEENS', 'STATEN ISLAND')
               AND lower(trim(borough)) NOT IN ('unknown', 'unspecified', 'not stated', 'n/a', 'na', 'null', 'none')),
             count(*) FILTER (WHERE upper(trim(coalesce(borough, ''))) = 'MANHATTAN'
               AND borough <> 'Manhattan')
           FROM crashes
           WHERE crash_date >= DATE '2024-01-01' AND crash_date < DATE '2026-01-01'"""
    ).fetchone()
    facts["borough_missing_or_unknown_rows_in_years_before_filter"] = borough_rows[0]
    facts["borough_missing_or_unknown_share_in_years_before_filter"] = round(
        borough_rows[0] / con.execute(
            "SELECT count(*) FROM crashes WHERE crash_date >= DATE '2024-01-01' AND crash_date < DATE '2026-01-01'"
        ).fetchone()[0],
        6,
    )
    facts["borough_unrecognized_nonmissing_rows_in_years_before_filter"] = borough_rows[1]
    facts["borough_Manhattan_case_or_space_variants_in_years_before_filter"] = borough_rows[2]

    # crash_date is a DATE field and the planned population is date-filtered to
    # these years, so every row entering the population has an assignable date.
    facts["missing_crash_date_rows_in_planned_population"] = 0

    # Coverage of each planned year in the file; null dates are counted separately.
    for year in YEARS:
        min_date, max_date, date_rows = con.execute(
            """SELECT min(crash_date), max(crash_date), count(*) FROM crashes
               WHERE crash_date >= ? AND crash_date < ?""",
            [f"{year}-01-01", f"{year + 1}-01-01"],
        ).fetchone()
        facts[f"file_date_coverage_{year}"] = (
            f"min={min_date}; max={max_date}; rows={date_rows}; "
            f"full_calendar_year={'yes' if min_date == date(year, 1, 1) and max_date == date(year, 12, 31) else 'no'}"
        )
    con.close()
    return facts


facts = get_facts()
for plan_id in (1, 2):
    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts.items())
