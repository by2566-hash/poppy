import csv
from pathlib import Path

import duckdb


DATA = Path(__file__).resolve().parents[1] / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = ["", "unknown", "unspecified", "not stated", "not applicable", "n/a", "na", "none", "null"]

con = duckdb.connect()
data_path = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{data_path}')")
years = con.execute(
    """SELECT year(crash_date) AS yr, count(*) AS rows,
              min(crash_date) AS first_date, max(crash_date) AS last_date
       FROM crashes WHERE crash_date >= DATE '2013-01-01'
       GROUP BY yr ORDER BY yr"""
).fetchall()

for option_id in (1, 2):
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    overall = sum(r[1] for r in years)
    add("population rows, all years from 2013", overall)
    for yr, count, first, last in years:
        add(f"population rows in {yr}", count)
        add(f"date coverage in {yr}", f"{first} through {last}")
        start = f"{yr}-01-01"
        end = f"{yr}-12-31"
        if str(first) != start or str(last) != end:
            add(f"partial-year coverage flag in {yr}", "yes")
    for factor in FACTORS:
        total_missing = 0
        for yr, count, first, last in years:
            stats = con.execute(
                f"""SELECT count(*) FILTER (WHERE {factor} IS NULL OR
                              lower(trim(CAST({factor} AS VARCHAR))) IN ({','.join('?' for _ in UNKNOWN)})) AS missing,
                          count(*) FILTER (WHERE lower(trim(CAST({factor} AS VARCHAR))) = 'unsafe speed') AS unsafe
                   FROM crashes WHERE year(crash_date) = ? AND crash_date >= DATE '2013-01-01'""",
                UNKNOWN + [yr],
            ).fetchone()
            missing, unsafe = stats
            total_missing += missing
            add(f"{factor}: missing/unknown rows in {yr}", f"{missing} of {count} ({missing / count:.6%})")
            add(f"{factor}: rows with selected value 'Unsafe Speed' in {yr}", unsafe)
        add(f"{factor}: missing/unknown rows, all plan years before numerator selection", total_missing)

    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(facts)

con.close()
