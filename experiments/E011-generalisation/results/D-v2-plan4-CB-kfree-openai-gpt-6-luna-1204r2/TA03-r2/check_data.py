import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
PARQUET = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
CONN = duckdb.connect()
CONN.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{PARQUET}')")

yearly = CONN.execute(
    """
    SELECT year(crash_date) AS yr, count(*) AS rows,
           min(crash_date) AS first_date, max(crash_date) AS last_date
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01'
    GROUP BY 1 ORDER BY 1
    """
).fetchall()

for option_id in (1, 2):
    facts = []

    def add(fact, value):
        facts.append((fact, value))

    final_rows = sum(row[1] for row in yearly if 2013 <= row[0] <= 2025)
    add("Rows in all crashes dated 2013-2025 (candidate final-year population)", final_rows)
    null_dates = CONN.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
    add("Rows with missing crash_date before the date/year filter (cannot assign to a year)", null_dates)
    for yr, count, first_date, last_date in yearly:
        add(f"Rows dated {yr}", count)
        add(f"Date coverage in {yr}", f"{first_date} through {last_date}")

    # Check every factor field before the speed-label condition is applied.
    for factor in FACTORS:
        result = CONN.execute(
            f"""
            SELECT count(*) FILTER (
                       WHERE {factor} IS NULL OR trim({factor}) = ''
                          OR lower(trim({factor})) IN
                             ('unknown', 'not known', 'not applicable', 'n/a', 'na', 'none', 'null', 'nan')
                   ),
                   count(*) FILTER (WHERE lower(trim({factor})) = 'unspecified')
            FROM crashes
            WHERE crash_date >= DATE '2013-01-01'
              AND crash_date < DATE '2026-01-01'
            """
        ).fetchone()
        add(f"{factor}: missing/unknown rows, 2013-2025 before speed-label filter", result[0])
        add(f"{factor}: 'Unspecified' default rows, 2013-2025 before speed-label filter", result[1])

    speed_predicate = " OR ".join(
        f"lower(trim({factor})) = 'unsafe speed'" for factor in FACTORS
    )
    qualifying = CONN.execute(
        f"""
        SELECT year(crash_date), count(*)
        FROM crashes
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
          AND ({speed_predicate})
        GROUP BY 1 ORDER BY 1
        """
    ).fetchall()
    qualifying_by_year = dict(qualifying)
    for yr in range(2013, 2026):
        add(f"Crashes with Unsafe Speed in any factor, {yr} (planned numerator rows)", qualifying_by_year.get(yr, 0))

    outpath = OUT / f"check_{option_id}.csv"
    with outpath.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
