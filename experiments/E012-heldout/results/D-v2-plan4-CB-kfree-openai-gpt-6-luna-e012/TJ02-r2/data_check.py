import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
PARQUET = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
YEARS = range(2013, 2026)

con = duckdb.connect()
parquet_sql_path = str(PARQUET).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{parquet_sql_path}')")

date_missing = con.execute(
    "SELECT count(*) FROM crashes WHERE crash_date IS NULL"
).fetchone()[0]
year_rows = con.execute(
    """
    SELECT year(crash_date) AS yr, count(*) AS n,
           min(crash_date) AS first_date, max(crash_date) AS last_date
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY yr ORDER BY yr
    """
).fetchall()
year_map = {row[0]: row[1:] for row in year_rows}


def write_checks(option_id, facts):
    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)


common = [
    ("crash_date missing rows in file (date filter cannot assign these to a plan year)", date_missing),
    ("crash_date storage type; non-NULL empty/unknown/unparseable dates", "DATE; impossible/unparseable values cannot be represented; no empty/unknown strings"),
]

facts1 = list(common)
facts2 = list(common)
for year in YEARS:
    n, first_date, last_date = year_map.get(year, (0, None, None))
    facts1.append((f"rows in plan year {year}", n))
    facts1.append((f"year {year} date coverage", f"{first_date} through {last_date}" if n else "no rows"))
    facts2.append((f"crash rows before outcome filter in plan year {year}", n))
    facts2.append((f"year {year} date coverage", f"{first_date} through {last_date}" if n else "no rows"))

facts2.append(("rows in plan population and years before outcome filter", sum(row[1] for row in year_rows)))
facts2.append(("rows missing number_of_persons_injured in plan years", con.execute("""
    SELECT count(*) FROM crashes WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01' AND number_of_persons_injured IS NULL
""").fetchone()[0]))
facts2.append(("rows missing number_of_persons_killed in plan years", con.execute("""
    SELECT count(*) FROM crashes WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01' AND number_of_persons_killed IS NULL
""").fetchone()[0]))
facts2.append(("rows with either summed person-count field missing in plan years", con.execute("""
    SELECT count(*) FROM crashes WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
      AND (number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL)
""").fetchone()[0]))
facts2.append(("rows in final plan population with both person-count fields present", con.execute("""
    SELECT count(*) FROM crashes WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
      AND number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
""").fetchone()[0]))
for year in YEARS:
    facts2.append((f"rows missing number_of_persons_injured in {year}", con.execute("""
        SELECT count(*) FROM crashes WHERE year(crash_date) = ?
          AND number_of_persons_injured IS NULL
    """, [year]).fetchone()[0]))
    facts2.append((f"rows missing number_of_persons_killed in {year}", con.execute("""
        SELECT count(*) FROM crashes WHERE year(crash_date) = ?
          AND number_of_persons_killed IS NULL
    """, [year]).fetchone()[0]))
    facts2.append((f"rows in final plan population in {year}", con.execute("""
        SELECT count(*) FROM crashes WHERE year(crash_date) = ?
          AND number_of_persons_injured IS NOT NULL
          AND number_of_persons_killed IS NOT NULL
    """, [year]).fetchone()[0]))

write_checks(1, facts1)
write_checks(2, facts2)
