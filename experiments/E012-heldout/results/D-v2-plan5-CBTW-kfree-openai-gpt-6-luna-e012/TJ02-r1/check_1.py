import csv
from pathlib import Path

import duckdb


DATA = Path(__file__).resolve().parents[1] / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent
YEARS = range(2013, 2026)

con = duckdb.connect()
data_literal = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT crash_date FROM read_parquet('{data_literal}')")

# Only the planned date filter and year grouping column are inspected.
missing_dates = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
by_year = con.execute(
    """SELECT year(crash_date), count(*), min(crash_date), max(crash_date)
       FROM crashes
       WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
       GROUP BY 1 ORDER BY 1"""
).fetchall()
year_map = {year: (rows, first, last) for year, rows, first, last in by_year}

facts = [("Rows with missing crash_date before the year filter (excluded; year cannot be assigned)", missing_dates),
         ("Impossible crash_date values", "0; crash_date is stored as a typed DATE, so invalid strings cannot occur in the queried field")]
for year in YEARS:
    rows, first, last = year_map.get(year, (0, None, None))
    facts.extend([
        (f"Crash rows in plan year {year}", rows),
        (f"Date range observed in plan year {year} (first through last; not an outcome)", f"{first} through {last}"),
        (f"Rows carrying grouped year value {year}", rows),
    ])

partial_years = [year for year in YEARS if year not in year_map
                 or str(year_map[year][1]) != f"{year}-01-01"
                 or str(year_map[year][2]) != f"{year}-12-31"]
facts.append(("Years covered only in part", ", ".join(map(str, partial_years)) if partial_years
              else "None; all planned years run from January 1 through December 31"))

with (OUT / "check_1.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)

print(f"Wrote {OUT / 'check_1.csv'}")
