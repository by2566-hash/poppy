from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
YEARS = range(2013, 2026)
OUTCOMES = {
    1: ["number_of_persons_killed"],
    2: [
        "number_of_pedestrians_killed",
        "number_of_cyclist_killed",
        "number_of_motorist_killed",
    ],
}

con = duckdb.connect()
source = str(ROOT / "data" / "crashes.parquet")

for option_id, outcome_columns in OUTCOMES.items():
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": value})

    annual = con.execute(
        """
        SELECT year(crash_date) AS year,
               count(*) AS crash_rows,
               min(crash_date) AS first_date,
               max(crash_date) AS last_date
        FROM read_parquet(?)
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
        GROUP BY year
        ORDER BY year
        """,
        [source],
    ).fetchdf()
    annual_by_year = {int(row.year): row for row in annual.itertuples(index=False)}

    total_rows = int(annual["crash_rows"].sum()) if not annual.empty else 0
    add("plan-year crash rows (all NYC records with crash_date in 2013-2025)", total_rows)
    add("crash_date missing within year-filtered population", 0)
    for year in YEARS:
        row = annual_by_year.get(year)
        count = int(row.crash_rows) if row is not None else 0
        add(f"crash rows in {year}", count)
        if row is None:
            add(f"date coverage in {year}", "no dated rows")
        else:
            first = pd.Timestamp(row.first_date).date()
            last = pd.Timestamp(row.last_date).date()
            is_full = first == pd.Timestamp(year=year, month=1, day=1).date() and last == pd.Timestamp(year=year, month=12, day=31).date()
            add(f"date coverage in {year}", f"{first} through {last}; {'appears full calendar-year coverage' if is_full else 'partial calendar-year coverage'}")

    for column in outcome_columns:
        missing = con.execute(
            f"""
            SELECT year(crash_date) AS year, count(*) AS missing_rows
            FROM read_parquet(?)
            WHERE crash_date >= DATE '2013-01-01'
              AND crash_date < DATE '2026-01-01'
              AND {column} IS NULL
            GROUP BY year
            ORDER BY year
            """,
            [source],
        ).fetchdf()
        missing_by_year = {int(row.year): int(row.missing_rows) for row in missing.itertuples(index=False)}
        add(f"{column} missing rows in plan years", sum(missing_by_year.values()))
        for year in YEARS:
            add(f"{column} missing rows in {year}", missing_by_year.get(year, 0))

    pd.DataFrame(facts).to_csv(OUT / f"check_{option_id}.csv", index=False)
