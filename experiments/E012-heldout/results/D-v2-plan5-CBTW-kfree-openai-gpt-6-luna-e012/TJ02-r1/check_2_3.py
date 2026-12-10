import csv
from pathlib import Path

import duckdb


DATA = Path(__file__).resolve().parents[1] / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent
YEARS = range(2013, 2026)
OUTCOMES = ["number_of_persons_injured", "number_of_persons_killed"]

con = duckdb.connect()
data_literal = str(DATA).replace("'", "''")
con.execute(
    "CREATE VIEW crashes AS SELECT crash_date, number_of_persons_injured, number_of_persons_killed "
    f"FROM read_parquet('{data_literal}')"
)

# Date and person-outcome columns are the only columns used by these plans.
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

eligible = sum(rows for rows, _, _ in year_map.values())
for column in OUTCOMES:
    # Only missing-value counts are computed for these columns during checks.
    missing = con.execute(
        f"""SELECT count(*) FROM crashes
            WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
              AND {column} IS NULL"""
    ).fetchone()[0]
    facts.append((f"{column}: rows missing in 2013-2025 before outcome filter",
                  f"{missing} of {eligible} ({missing / eligible:.6%})"))
    missing_by_year = con.execute(
        f"""SELECT year(crash_date), count(*), count(*) FILTER (WHERE {column} IS NULL)
            FROM crashes
            WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
            GROUP BY 1 ORDER BY 1"""
    ).fetchall()
    year_missing = {year: (rows, n_missing) for year, rows, n_missing in missing_by_year}
    for year in YEARS:
        rows, n_missing = year_missing.get(year, (0, 0))
        share = n_missing / rows if rows else 0
        facts.append((f"{column}: missing in year {year} before outcome filter",
                      f"{n_missing} of {rows} ({share:.6%})"))

# Counts of rows only, based solely on the planned complete-case filter.
complete_by_year = con.execute(
    """SELECT year(crash_date), count(*) FROM crashes
       WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
         AND number_of_persons_injured IS NOT NULL
         AND number_of_persons_killed IS NOT NULL
       GROUP BY 1 ORDER BY 1"""
).fetchall()
complete = dict(complete_by_year)
for year in YEARS:
    eligible_year = year_map.get(year, (0, None, None))[0]
    included = complete.get(year, 0)
    facts.append((f"Plan 2/3 complete-outcome crash rows in year {year}", included))
    facts.append((f"Plan 2/3 rows excluded by missing person outcome count in year {year}", eligible_year - included))

partial_years = [year for year in YEARS if year not in year_map
                 or str(year_map[year][1]) != f"{year}-01-01"
                 or str(year_map[year][2]) != f"{year}-12-31"]
facts.append(("Years covered only in part", ", ".join(map(str, partial_years)) if partial_years
              else "None; all planned years run from January 1 through December 31"))

for plan_id in (2, 3):
    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

print(f"Wrote {OUT / 'check_2.csv'} and {OUT / 'check_3.csv'}")
