import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = "('UNKNOWN', 'UNSPECIFIED', 'UNREPORTED', 'NOT REPORTED', 'N/A', 'NA', 'NONE')"
SPEED_REPORTED = " OR ".join(
    f"UPPER(TRIM(COALESCE({col}, ''))) = 'UNSAFE SPEED'" for col in FACTORS
)


for plan_id in (1, 2, 3):
    facts = []

    def add(fact, value):
        facts.append((fact, value))

    con = duckdb.connect()
    parquet_path = str(ROOT / "data" / "crashes.parquet").replace("'", "''")
    con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{parquet_path}')")

    date_stats = con.execute(
        """
        SELECT COUNT(*) AS rows_total,
               COUNT(*) FILTER (WHERE crash_date IS NULL) AS date_null,
               MIN(crash_date) AS min_date,
               MAX(crash_date) AS max_date
        FROM crashes
        """
    ).fetchone()
    add("source rows", date_stats[0])
    add("crash_date missing/null rows in source (not assignable to a plan year)", date_stats[1])
    add("source minimum crash_date", date_stats[2])
    add("source maximum crash_date", date_stats[3])

    yearly = con.execute(
        """
        SELECT YEAR(crash_date) AS year, COUNT(*) AS rows,
               MIN(crash_date) AS first_date, MAX(crash_date) AS last_date,
               (MIN(crash_date) > MAKE_DATE(YEAR(crash_date), 1, 1)
                OR MAX(crash_date) < MAKE_DATE(YEAR(crash_date), 12, 31)) AS calendar_year_partial
        FROM crashes
        WHERE crash_date >= DATE '2013-01-01'
        GROUP BY YEAR(crash_date)
        ORDER BY year
        """
    ).fetchall()
    add("initial-plan rows, crash_date year >= 2013", sum(row[1] for row in yearly))
    selected_rows = sum(row[1] for row in yearly if row[0] <= 2025)
    add("final-plan population rows, full calendar years 2013-2025", selected_rows)
    for year, count, first_date, last_date, partial in yearly:
        add(f"crash rows in {year}", count)
        add(f"{year} first recorded date", first_date)
        add(f"{year} last recorded date", last_date)
        add(f"{year} appears partial by calendar-date coverage", bool(partial))
        if year == 2026:
            add("rows in partial 2026 excluded from final plan", count)

    # Plan filter column check is conducted before its filter on all source rows.
    add("crash_date missing/null rows before year filter", date_stats[1])

    # Grouping columns are checked within the selected crash population.
    for col in FACTORS:
        row = con.execute(
            f"""
            SELECT COUNT(*) FILTER (WHERE {col} IS NULL) AS nulls,
                   COUNT(*) FILTER (WHERE {col} IS NOT NULL AND TRIM({col}) = '') AS blanks,
                   COUNT(*) FILTER (WHERE UPPER(TRIM(COALESCE({col}, ''))) IN {UNKNOWN}) AS unknown_tokens,
                   COUNT(*) FILTER (WHERE UPPER(TRIM(COALESCE({col}, ''))) = 'UNSPECIFIED') AS default_unspecified
            FROM crashes
            WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
            """
        ).fetchone()
        add(f"{col} NULL rows in population", row[0])
        add(f"{col} blank-string rows in population", row[1])
        add(f"{col} unknown/unspecified-token rows in population", row[2])
        add(f"{col} Unspecified default-value rows in population", row[3])

    for year, count, first_date, last_date, partial in yearly:
        if year > 2025:
            continue
        factor1_missing = con.execute(
            """
            SELECT COUNT(*) FILTER (
                       WHERE contributing_factor_vehicle_1 IS NULL
                          OR TRIM(contributing_factor_vehicle_1) = ''
                          OR UPPER(TRIM(COALESCE(contributing_factor_vehicle_1, ''))) IN ('UNKNOWN', 'UNSPECIFIED', 'UNREPORTED', 'NOT REPORTED', 'N/A', 'NA', 'NONE')
                   )
            FROM crashes
            WHERE YEAR(crash_date) = ?
            """,
            [year],
        ).fetchone()[0]
        add(f"{year} factor_vehicle_1 missing/unknown/default rows", factor1_missing)

    absent_any = con.execute(
        """
        SELECT COUNT(*) FILTER (WHERE """
        + " OR ".join(
            f"({col} IS NULL OR TRIM({col}) = '' OR UPPER(TRIM(COALESCE({col}, ''))) IN {UNKNOWN})"
            for col in FACTORS
        )
        + ") FROM crashes WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
    ).fetchone()[0]
    add("population rows with at least one missing/unknown factor field", absent_any)

    if plan_id == 3:
        speed_rows = con.execute(
            f"""
            SELECT COUNT(*)
            FROM crashes
            WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
              AND ({SPEED_REPORTED})
            """
        ).fetchone()[0]
        add("eligible crash rows with explicit Unsafe Speed factor, full years 2013-2025", speed_rows)
        for year, count, first_date, last_date, partial in yearly:
            if year > 2025:
                continue
            speed_year_rows = con.execute(
                f"""
                SELECT COUNT(*)
                FROM crashes
                WHERE YEAR(crash_date) = ? AND ({SPEED_REPORTED})
                """,
                [year],
            ).fetchone()[0]
            add(f"eligible crash rows with explicit Unsafe Speed factor in {year}", speed_year_rows)
        for col in ("number_of_persons_injured", "number_of_persons_killed"):
            missing = con.execute(
                f"""
                SELECT COUNT(*) FILTER (WHERE {col} IS NULL)
                FROM crashes
                WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
                  AND ({SPEED_REPORTED})
                """
            ).fetchone()[0]
            add(f"{col} missing rows in final-plan population", missing)
        missing_either = con.execute(
            f"""
            SELECT COUNT(*) FILTER (
                WHERE number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL
            )
            FROM crashes
            WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
              AND ({SPEED_REPORTED})
            """
        ).fetchone()[0]
        add("rows with either persons injured or persons killed missing in final-plan population", missing_either)

    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
    con.close()
