import csv
from pathlib import Path

import duckdb


DATA = Path("data/crashes.parquet")
OUT = Path("out")
DEATH_COLUMNS = {
    1: "number_of_persons_killed",
    2: "number_of_pedestrians_killed",
}

con = duckdb.connect()
for option_id, death_column in DEATH_COLUMNS.items():
    # Only the date used for population/year selection and the plan's summed
    # death field are read for this framing.
    annual_rows = con.execute(
        f"""
        SELECT
            year(crash_date) AS year,
            min(crash_date) AS min_date,
            max(crash_date) AS max_date,
            count(*) AS all_rows,
            count(*) FILTER (WHERE month(crash_date) <= 6) AS population_rows,
            count(*) FILTER (
                WHERE month(crash_date) <= 6 AND {death_column} IS NULL
            ) AS missing_death,
            count(*) FILTER (WHERE month(crash_date) = 1) AS month_1,
            count(*) FILTER (WHERE month(crash_date) = 2) AS month_2,
            count(*) FILTER (WHERE month(crash_date) = 3) AS month_3,
            count(*) FILTER (WHERE month(crash_date) = 4) AS month_4,
            count(*) FILTER (WHERE month(crash_date) = 5) AS month_5,
            count(*) FILTER (WHERE month(crash_date) = 6) AS month_6
        FROM read_parquet(?)
        WHERE crash_date IS NOT NULL
        GROUP BY year
        ORDER BY year
        """,
        [str(DATA)],
    ).fetchall()
    null_date_rows = con.execute(
        "SELECT count(*) FROM read_parquet(?) WHERE crash_date IS NULL", [str(DATA)]
    ).fetchone()[0]
    default_dates = con.execute(
        """
        SELECT crash_date, count(*) AS rows
        FROM read_parquet(?)
        WHERE crash_date IN (DATE '0001-01-01', DATE '1900-01-01', DATE '1970-01-01', DATE '9999-12-31')
        GROUP BY crash_date
        """,
        [str(DATA)],
    ).fetchall()

    facts = [("rows with missing crash_date (cannot assign to a year)", null_date_rows)]
    facts.append(("crash_date impossible values", "none; stored as DATE"))
    facts.append(("known sentinel/default crash_date values", repr(default_dates) if default_dates else "none found"))
    for (year, min_date, max_date, all_rows, population_rows, missing_death, *month_rows) in annual_rows:
        jan1 = min_date.replace(month=1, day=1)
        jun30 = min_date.replace(month=6, day=30)
        facts.extend(
            [
                (f"{year}: rows with known crash_date before first-half filter", all_rows),
                (
                    f"{year}: crash_date missing share among rows assignable to this year",
                    "0% (no NULL dates in file)" if null_date_rows == 0 else "not calculable; NULL dates cannot be assigned to a year",
                ),
                (f"{year}: all-file crash_date range", f"{min_date} through {max_date}"),
                (
                    f"{year}: observed date range spans Jan 1-Jun 30 (coverage proxy)",
                    "yes" if min_date <= jan1 and max_date >= jun30 else "no",
                ),
                (f"{year}: rows in Jan 1-Jun 30 population", population_rows),
                (f"{year}: population rows missing {death_column}", missing_death),
            ]
        )
        facts.extend(
            (f"{year}: rows selected by crash_date month {month}", count)
            for month, count in enumerate(month_rows, start=1)
        )

    with (OUT / f"check_{option_id}.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

con.close()
