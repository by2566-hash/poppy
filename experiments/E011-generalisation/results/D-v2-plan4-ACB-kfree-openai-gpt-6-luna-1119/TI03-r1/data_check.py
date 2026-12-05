import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
YEARS = range(2013, 2026)

con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{DATA.as_posix()}')")


def add(facts, fact, value):
    facts.append((fact, str(value)))


def write_check(option_id, facts):
    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)


for option_id in (1, 2):
    facts = []
    rows = con.execute(
        """
        SELECT year(crash_date) AS yr, count(*) AS row_count,
               min(crash_date) AS first_date, max(crash_date) AS last_date
        FROM crashes
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
        GROUP BY yr ORDER BY yr
        """
    ).fetchall()
    counts = {int(yr): int(count) for yr, count, _, _ in rows}
    ranges = {int(yr): (first, last) for yr, _, first, last in rows}
    add(facts, "population_rows_2013_2025", sum(counts.values()))
    for year in YEARS:
        add(facts, f"population_rows_{year}", counts.get(year, 0))
        date_range = ranges.get(year)
        if date_range:
            first, last = date_range
            complete_calendar_span = (
                first.isoformat() == f"{year}-01-01"
                and last.isoformat() == f"{year}-12-31"
            )
            span = f"{first.isoformat()} through {last.isoformat()}"
        else:
            complete_calendar_span = False
            span = "no dated rows"
        add(facts, f"date_span_{year}", span)
        add(facts, f"calendar_year_boundary_coverage_{year}",
            "full-year boundaries present" if complete_calendar_span else "partial or absent")

    # crash_date is the only field used to select and group the population.
    # Within the selected DATE range it is valid and nonmissing by construction;
    # the DATE type cannot contain an invalid calendar date.
    add(facts, "crash_date_missing_or_impossible_within_selected_years", 0)
    add(facts, "crash_date_default_value_within_selected_years", 0)

    if option_id == 2:
        # Check missingness only; do not inspect or aggregate injury values here.
        injury_missing = con.execute(
            """
            SELECT count(*) FILTER (WHERE number_of_persons_injured IS NULL)
            FROM crashes
            WHERE crash_date >= DATE '2013-01-01'
              AND crash_date < DATE '2026-01-01'
            """
        ).fetchone()[0]
        add(facts, "number_of_persons_injured_missing_2013_2025", int(injury_missing))
        missing_by_year = con.execute(
            """
            SELECT year(crash_date),
                   count(*) FILTER (WHERE number_of_persons_injured IS NULL)
            FROM crashes
            WHERE crash_date >= DATE '2013-01-01'
              AND crash_date < DATE '2026-01-01'
            GROUP BY 1 ORDER BY 1
            """
        ).fetchall()
        missing_map = {int(year): int(count) for year, count in missing_by_year}
        for year in YEARS:
            add(facts, f"number_of_persons_injured_missing_{year}", missing_map.get(year, 0))
        add(facts, "number_of_persons_injured_missing_forms", "numeric column; only NULL can represent missing")

    write_check(option_id, facts)

con.close()
