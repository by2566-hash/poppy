import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
YEARS = range(2013, 2026)


def save_facts(option_id, facts):
    path = OUT / f"check_{option_id}.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows({"fact": fact, "value": value} for fact, value in facts)


con = duckdb.connect()
con.execute("SET threads=4")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{PARQUET.as_posix()}')")

# The date is the period filter and grouping variable. Null/default date checks
# are made before applying the date filter because such rows cannot be assigned
# to a requested year. All other checks are limited to 2013–2025 rows.
date_global = con.execute(
    """
    SELECT count(*) FILTER (WHERE crash_date IS NULL),
           count(*) FILTER (WHERE crash_date IN (DATE '0001-01-01', DATE '1900-01-01', DATE '1970-01-01')),
           min(crash_date), max(crash_date)
    FROM crashes
    """
).fetchone()
year_rows = con.execute(
    """
    SELECT year(crash_date) AS yr, count(*) AS n, min(crash_date), max(crash_date)
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY yr ORDER BY yr
    """
).fetchall()
year_data = {int(row[0]): row[1:] for row in year_rows}

death_cols = {
    1: ["number_of_persons_killed"],
    2: ["number_of_persons_killed"],
    3: ["number_of_pedestrians_killed", "number_of_cyclist_killed", "number_of_motorist_killed"],
}

for option_id, columns in death_cols.items():
    facts = [
        ("Rows with missing crash_date before year filter (not assignable to a year)", date_global[0]),
        ("Rows at exact default/sentinel crash_date 0001-01-01, 1900-01-01, or 1970-01-01 before year filter", date_global[1]),
        ("Overall crash_date coverage (minimum to maximum; date only)", f"{date_global[2]} to {date_global[3]}"),
    ]
    for year in YEARS:
        values = year_data.get(year)
        n, min_date, max_date = values if values else (0, None, None)
        facts.append((f"Rows in plan population and year {year}", n))
        facts.append((f"Date coverage in year {year} (minimum to maximum)", f"{min_date} to {max_date}" if n else "no rows"))
        if n and (str(min_date) != f"{year}-01-01" or str(max_date) != f"{year}-12-31"):
            facts.append((f"Year {year} is only partially covered in file", "yes"))
    for column in columns:
        missing = con.execute(
            f"""SELECT count(*) FROM crashes
                WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
                  AND {column} IS NULL"""
        ).fetchone()[0]
        facts.append((f"Rows in 2013–2025 with missing {column} (missingness only; no outcome values counted)", missing))
        for year in YEARS:
            missing_year = con.execute(
                f"""SELECT count(*) FROM crashes
                    WHERE crash_date >= DATE '{year}-01-01' AND crash_date < DATE '{year + 1}-01-01'
                      AND {column} IS NULL"""
            ).fetchone()[0]
            facts.append((f"Rows in {year} with missing {column} (missingness only; no outcome values counted)", missing_year))
    save_facts(option_id, facts)

con.close()
