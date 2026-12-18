import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
YEARS = range(2014, 2026)
DEATH_COLUMNS = {
    1: ["number_of_persons_killed"],
    2: [
        "number_of_pedestrians_killed",
        "number_of_cyclist_killed",
        "number_of_motorist_killed",
    ],
}

con = duckdb.connect()
data_path = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{data_path}')")

for option_id, death_columns in DEATH_COLUMNS.items():
    facts = []
    in_population = "crash_date >= DATE '2014-01-01' AND crash_date < DATE '2026-01-01'"
    annual = con.execute(
        f"""
        SELECT year(crash_date) AS yr, count(*) AS row_count,
               min(crash_date) AS first_date, max(crash_date) AS last_date,
               count(*) FILTER (WHERE day(crash_date) = 1 AND month(crash_date) = 1) AS jan_1_rows
        FROM crashes
        WHERE {in_population}
        GROUP BY yr ORDER BY yr
        """
    ).fetchall()
    annual_by_year = {row[0]: row[1:] for row in annual}
    total = sum(row[1] for row in annual)
    facts.append(("population_rows_2014_2025", total))

    for year in YEARS:
        row = annual_by_year.get(year)
        if row is None:
            facts.append((f"rows_{year}", 0))
            facts.append((f"date_coverage_{year}", "no rows"))
            facts.append((f"crash_date_jan_1_rows_{year}", 0))
        else:
            row_count, first_date, last_date, jan_1_rows = row
            facts.append((f"rows_{year}", row_count))
            facts.append((f"date_coverage_{year}", f"{first_date} through {last_date}"))
            facts.append((f"crash_date_jan_1_rows_{year}", jan_1_rows))

    date_quality = con.execute(
        f"""
        SELECT count(*) FILTER (WHERE crash_date IS NULL) AS missing_dates,
               count(*) FILTER (WHERE crash_date = DATE '1970-01-01') AS epoch_default_dates,
               count(*) FILTER (WHERE day(crash_date) = 1 AND month(crash_date) = 1) AS jan_1_dates
        FROM crashes WHERE {in_population}
        """
    ).fetchone()
    facts.extend(
        [
            ("crash_date_missing_rows_in_population", date_quality[0]),
            ("crash_date_epoch_default_rows_in_population", date_quality[1]),
            ("crash_date_jan_1_rows_in_population", date_quality[2]),
        ]
    )

    null_select = ", ".join(
        f"count(*) FILTER (WHERE {column} IS NULL) AS missing_{column}"
        for column in death_columns
    )
    null_counts = con.execute(
        f"SELECT {null_select} FROM crashes WHERE {in_population}"
    ).fetchone()
    for column, count in zip(death_columns, null_counts):
        facts.append((f"{column}_missing_rows_in_population", count))

    with (OUT / f"check_{option_id}.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

con.close()
