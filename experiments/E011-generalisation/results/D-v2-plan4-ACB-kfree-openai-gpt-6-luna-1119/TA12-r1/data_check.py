from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)
con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{DATA}')")

for option_id, outcomes in {
    1: ["number_of_persons_injured", "number_of_persons_killed"],
    2: ["number_of_persons_injured", "number_of_persons_killed"],
}.items():
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    total = con.execute("SELECT COUNT(*) FROM crashes").fetchone()[0]
    missing_date = con.execute(
        "SELECT COUNT(*) FROM crashes WHERE crash_date IS NULL"
    ).fetchone()[0]
    add("all_rows_in_file", total)
    add("crash_date_missing_or_unusable_count", missing_date)
    add(
        "crash_date_default_or_sentinel_counts",
        con.execute(
            """SELECT CAST(crash_date AS VARCHAR), COUNT(*)
               FROM crashes
               WHERE crash_date IN (DATE '0001-01-01', DATE '1900-01-01',
                                    DATE '1970-01-01', DATE '1901-01-01')
               GROUP BY crash_date ORDER BY crash_date"""
        ).fetchall(),
    )
    date_range = con.execute(
        "SELECT MIN(crash_date), MAX(crash_date) FROM crashes"
    ).fetchone()
    add("usable_crash_date_min_and_max", f"{date_range[0]} through {date_range[1]}")

    yearly = con.execute(
        f"""SELECT YEAR(crash_date) AS year, COUNT(*) AS crash_rows,
                   COUNT(*) FILTER (WHERE {outcomes[0]} IS NULL) AS missing_injured,
                   COUNT(*) FILTER (WHERE {outcomes[1]} IS NULL) AS missing_killed,
                   COUNT(*) FILTER (WHERE {outcomes[0]} IS NULL OR {outcomes[1]} IS NULL)
                       AS missing_either
            FROM crashes WHERE crash_date IS NOT NULL
            GROUP BY year ORDER BY year"""
    ).df()
    add("rows_with_usable_year", int(yearly.crash_rows.sum()))
    add("yearly_crash_row_counts", yearly[["year", "crash_rows"]].to_dict("records"))

    partial = []
    yearly_dates = con.execute(
        """SELECT YEAR(crash_date) AS year, MIN(crash_date) AS first_date,
                  MAX(crash_date) AS last_date, COUNT(*) AS crash_rows
           FROM crashes WHERE crash_date IS NOT NULL GROUP BY year ORDER BY year"""
    ).df()
    for row in yearly_dates.itertuples(index=False):
        first = pd.Timestamp(row.first_date)
        last = pd.Timestamp(row.last_date)
        start = pd.Timestamp(year=int(row.year), month=1, day=1)
        end = pd.Timestamp(year=int(row.year), month=12, day=31)
        if first > start or last < end:
            partial.append(
                {"year": int(row.year), "first_date": str(row.first_date),
                 "last_date": str(row.last_date), "rows": int(row.crash_rows)}
            )
    add("years_with_partial_calendar_date_coverage", partial)

    for row in yearly.itertuples(index=False):
        year = int(row.year)
        count = int(row.crash_rows)
        add(f"{year}_crash_rows", count)
        add(f"{year}_missing_number_of_persons_injured_count", int(row.missing_injured))
        add(f"{year}_missing_number_of_persons_killed_count", int(row.missing_killed))
        add(f"{year}_rows_missing_either_outcome_count", int(row.missing_either))
        add(
            f"{year}_rows_eligible_after_outcome_missing_filter",
            count - int(row.missing_either),
        )
    pd.DataFrame(facts, columns=["fact", "value"]).to_csv(
        OUT / f"check_{option_id}.csv", index=False
    )

con.close()
