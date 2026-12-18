import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
DATA = str(ROOT / "data" / "crashes.parquet")
OUT = ROOT / "out"
YEARS = range(2014, 2026)

con = duckdb.connect()
con.execute(
    "CREATE VIEW crashes AS SELECT crash_date, number_of_persons_killed "
    f"FROM read_parquet('{DATA.replace(chr(39), chr(39) * 2)}')"
)

for option_id in (1, 2):
    facts = []

    def add(fact, value):
        facts.append((fact, str(value)))

    add("population rows, 2014-2025 with non-NULL crash_date", con.execute(
        "SELECT COUNT(*) FROM crashes WHERE crash_date >= DATE '2014-01-01' AND crash_date < DATE '2026-01-01'"
    ).fetchone()[0])
    add("rows with missing crash_date (unassignable to a plan year)", con.execute(
        "SELECT COUNT(*) FROM crashes WHERE crash_date IS NULL"
    ).fetchone()[0])
    add("2014-2025 rows with missing number_of_persons_killed", con.execute(
        "SELECT COUNT(*) FROM crashes WHERE crash_date >= DATE '2014-01-01' "
        "AND crash_date < DATE '2026-01-01' AND number_of_persons_killed IS NULL"
    ).fetchone()[0])

    for year in YEARS:
        year_rows, first_date, last_date = con.execute(
            "SELECT COUNT(*), MIN(crash_date), MAX(crash_date) FROM crashes "
            "WHERE crash_date >= ?::DATE AND crash_date < ?::DATE",
            [f"{year}-01-01", f"{year + 1}-01-01"],
        ).fetchone()
        outcome_missing = con.execute(
            "SELECT COUNT(*) FROM crashes WHERE crash_date >= ?::DATE AND crash_date < ?::DATE "
            "AND number_of_persons_killed IS NULL",
            [f"{year}-01-01", f"{year + 1}-01-01"],
        ).fetchone()[0]
        add(f"{year} population crash rows", year_rows)
        add(f"{year} rows with missing number_of_persons_killed", outcome_missing)
        if year_rows == 0:
            coverage = "no dated rows"
        else:
            coverage = f"{first_date} through {last_date}; date span does not cover whole calendar year"
            if str(first_date) == f"{year}-01-01" and str(last_date) == f"{year}-12-31":
                coverage = f"{first_date} through {last_date}; full calendar-year date span observed (does not prove complete reporting)"
        add(f"{year} date coverage", coverage)

    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

con.close()
