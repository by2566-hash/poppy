from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
OUTCOMES = ["number_of_persons_injured", "number_of_persons_killed"]

con = duckdb.connect()
for plan_id in (1, 2, 3):
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    # Per-year bounds identify partial edge years; final metrics use only the
    # complete calendar years 2013-2025.
    dates = con.execute(
        """
        SELECT year(crash_date) AS year, count(*) AS crash_rows,
               min(crash_date) AS first_date, max(crash_date) AS last_date
        FROM read_parquet(?)
        WHERE crash_date >= DATE '2013-01-01'
        GROUP BY year ORDER BY year
        """,
        [str(DATA)],
    ).fetchdf()
    add("final_plan_crash_rows_2013_2025", int(dates.loc[dates.year <= 2025, "crash_rows"].sum()))
    add("rows_with_null_crash_date_not_assignable_to_year", con.execute(
        "SELECT count(*) FROM read_parquet(?) WHERE crash_date IS NULL", [str(DATA)]
    ).fetchone()[0])
    add("rows_with_default_crash_date_1900_01_01_in_final_plan_years", con.execute(
        "SELECT count(*) FROM read_parquet(?) WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' AND crash_date = DATE '1900-01-01'",
        [str(DATA)],
    ).fetchone()[0])
    for row in dates.itertuples(index=False):
        yr = int(row.year)
        add(f"crash_rows_{yr}", int(row.crash_rows))
        add(f"first_crash_date_{yr}", row.first_date.date().isoformat())
        add(f"last_crash_date_{yr}", row.last_date.date().isoformat())
        add(f"year_{yr}_full_calendar_coverage",
            "yes" if row.first_date.strftime("%m-%d") == "01-01"
            and row.last_date.strftime("%m-%d") == "12-31" else "no")

    for col in FACTORS:
        quoted = f'"{col}"'
        result = con.execute(
            f"""
            SELECT
              count(*) FILTER (WHERE {quoted} IS NULL
                OR trim(CAST({quoted} AS VARCHAR)) = ''
                OR upper(trim(CAST({quoted} AS VARCHAR))) IN
                   ('UNKNOWN', 'UNSPECIFIED', 'NOT SPECIFIED', 'N/A', 'NA', 'NONE', 'NULL'))
                AS missing_or_unknown_rows,
              count(*) FILTER (WHERE upper(trim(CAST({quoted} AS VARCHAR))) = 'UNSPECIFIED')
                AS default_unspecified_rows,
              count(*) FILTER (WHERE regexp_full_match(trim(CAST({quoted} AS VARCHAR)), '[0-9]+'))
                AS numeric_only_label_rows
            FROM read_parquet(?)
            WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
            """,
            [str(DATA)],
        ).fetchone()
        add(f"{col}_rows_missing_or_unknown_before_attribution_filter", result[0])
        add(f"{col}_rows_at_default_unspecified_before_attribution_filter", result[1])
        add(f"{col}_rows_with_numeric_only_factor_label_before_attribution_filter", result[2])
        misspelling_rows = con.execute(
            f"""
            SELECT count(*) FROM read_parquet(?)
            WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
              AND upper(trim(CAST({quoted} AS VARCHAR))) = 'ILLNES'
            """,
            [str(DATA)],
        ).fetchone()[0]
        add(f"{col}_rows_with_Illnes_misspelling_before_attribution_filter", misspelling_rows)

    if plan_id == 3:
        for col in OUTCOMES:
            missing = con.execute(
                f'SELECT count(*) FROM read_parquet(?) WHERE crash_date >= DATE \'2013-01-01\' AND crash_date < DATE \'2026-01-01\' AND "{col}" IS NULL',
                [str(DATA)],
            ).fetchone()[0]
            add(f"{col}_rows_missing_in_final_plan_crash_population", missing)

    pd.DataFrame(facts, columns=["fact", "value"]).to_csv(OUT / f"check_{plan_id}.csv", index=False)

con.close()
