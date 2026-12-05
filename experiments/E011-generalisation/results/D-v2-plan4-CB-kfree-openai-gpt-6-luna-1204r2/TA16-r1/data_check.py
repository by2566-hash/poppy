import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "crashes.parquet"
FACTOR_COLUMNS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = "('unspecified', 'unknown', 'not known', 'not stated', 'not available', 'n/a', 'na', 'none', 'null', 'missing')"
IMPOSSIBLE_FACTOR = "('1', '80', 'illnes')"
FIRST_YEAR = 2013
LAST_YEAR = 2025


def run(option_id):
    plan_path = OUT / f"plan_{option_id}.json"
    plan = json.loads(plan_path.read_text())
    con = duckdb.connect()
    data_path = str(DATA).replace("'", "''")
    con.execute("CREATE VIEW crashes AS SELECT crash_date, " + ", ".join(FACTOR_COLUMNS) + f" FROM read_parquet('{data_path}')")
    con.execute("CREATE VIEW dated AS SELECT * FROM crashes WHERE crash_date IS NOT NULL")
    con.execute(f"CREATE VIEW plan_years AS SELECT * FROM dated WHERE year(crash_date) BETWEEN {FIRST_YEAR} AND {LAST_YEAR}")
    factors = " OR ".join(f"lower(trim(coalesce({c}, ''))) = 'alcohol involvement'" for c in FACTOR_COLUMNS)
    if option_id == 1:
        population_filter = f"({factors})"
    else:
        population_filter = "TRUE"

    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    base = con.execute("SELECT count(*), min(crash_date), max(crash_date) FROM crashes").fetchone()
    add("All dated rows in file (includes partial years)", con.execute("SELECT count(*) FROM dated").fetchone()[0])
    add("Rows with NULL crash_date", con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0])
    add("Earliest crash_date in file", base[1])
    add("Latest crash_date in file", base[2])
    add("Date placeholder rows (1900-01-01, 1970-01-01, or 0001-01-01)", con.execute("SELECT count(*) FROM crashes WHERE crash_date IN (DATE '1900-01-01', DATE '1970-01-01', DATE '0001-01-01')").fetchone()[0])
    add("Date placeholder rows in plan years (2013-2025)", con.execute("SELECT count(*) FROM plan_years WHERE crash_date IN (DATE '1900-01-01', DATE '1970-01-01', DATE '0001-01-01')").fetchone()[0])

    date_years = con.execute("SELECT year(crash_date) AS y, min(crash_date), max(crash_date), count(*) FROM dated GROUP BY y ORDER BY y").fetchall()
    add("Calendar years present", ", ".join(str(r[0]) for r in date_years))
    partial = []
    for year, min_date, max_date, _ in date_years:
        if min_date.month != 1 or min_date.day != 1 or max_date.month != 12 or max_date.day != 31:
            partial.append(f"{year}: observed date span {min_date} to {max_date}; endpoint occurrence dates do not by themselves establish coverage")
    add("Boundary/partial-year check", "; ".join(partial) if partial else "No boundary year has an observed span shorter than Jan 1-Dec 31; event dates alone cannot prove complete coverage")

    add("Excluded partial-year rows (2012 and 2026)", con.execute("SELECT count(*) FROM dated WHERE year(crash_date) NOT BETWEEN 2013 AND 2025").fetchone()[0])
    add("Rows in excluded partial years by calendar year", "; ".join(f"{r[0]}={r[1]}" for r in con.execute("SELECT year(crash_date), count(*) FROM dated WHERE year(crash_date) NOT BETWEEN 2013 AND 2025 GROUP BY 1 ORDER BY 1").fetchall()))

    for col in FACTOR_COLUMNS:
        missing = con.execute(
            f"SELECT count(*) FROM plan_years WHERE {col} IS NULL OR trim({col}) = '' OR lower(trim({col})) IN {UNKNOWN} OR lower(trim({col})) IN {IMPOSSIBLE_FACTOR}"
        ).fetchone()[0]
        impossible = con.execute(
            f"SELECT count(*) FROM plan_years WHERE lower(trim({col})) IN {IMPOSSIBLE_FACTOR}"
        ).fetchone()[0]
        unspecified = con.execute(
            f"SELECT count(*) FROM plan_years WHERE lower(trim(coalesce({col}, ''))) = 'unspecified'"
        ).fetchone()[0]
        add(f"{col}: missing/unknown rows before alcohol filter (2013-2025 rows)", missing)
        add(f"{col}: impossible/non-category values '1', '80', or 'Illnes' (2013-2025 rows)", impossible)
        add(f"{col}: default 'Unspecified' rows before alcohol filter (2013-2025 rows)", unspecified)

    where = f"WHERE {population_filter}" if population_filter != "TRUE" else ""
    pop_total = con.execute(f"SELECT count(*) FROM plan_years {where}").fetchone()[0]
    add("Rows in plan population (2013-2025)", pop_total)
    add("Rows in plan population by calendar year", "; ".join(f"{r[0]}={r[1]}" for r in con.execute(f"SELECT year(crash_date), count(*) FROM plan_years {where} GROUP BY 1 ORDER BY 1").fetchall()))
    add("Denominator rows by calendar year", "; ".join(f"{r[0]}={r[1]}" for r in con.execute("SELECT year(crash_date), count(*) FROM plan_years GROUP BY 1 ORDER BY 1").fetchall()))

    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(facts)


if __name__ == "__main__":
    run(1)
    run(2)
