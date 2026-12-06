import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"

con = duckdb.connect()
con.execute("SET threads TO 2")
year_rows = con.execute(
    """
    SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
           COUNT(*) AS row_count,
           MIN(crash_date) AS first_date,
           MAX(crash_date) AS last_date,
           COUNT(*) FILTER (WHERE crash_date IS NULL) AS missing_date_rows,
           COUNT(*) FILTER (WHERE number_of_persons_killed IS NULL) AS missing_killed_rows,
           COUNT(*) FILTER (WHERE number_of_persons_killed < 0) AS impossible_killed_rows,
           COUNT(*) FILTER (WHERE number_of_persons_killed = 0) AS zero_killed_rows,
           COUNT(*) FILTER (WHERE number_of_persons_killed >= 1) AS eligible_fatal_rows
    FROM read_parquet(?)
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY 1
    ORDER BY 1
    """,
    [str(DATA)],
).fetchall()

total = con.execute(
    """
    SELECT COUNT(*) AS row_count,
           COUNT(*) FILTER (WHERE number_of_persons_killed IS NULL) AS missing_killed_rows,
           COUNT(*) FILTER (WHERE number_of_persons_killed < 0) AS impossible_killed_rows,
           COUNT(*) FILTER (WHERE number_of_persons_killed = 0) AS zero_killed_rows,
           COUNT(*) FILTER (WHERE number_of_persons_killed >= 1) AS eligible_fatal_rows
    FROM read_parquet(?)
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    """,
    [str(DATA)],
).fetchone()

facts = [
    ("date-window rows 2013-01-01 through 2025-12-31", total[0]),
    ("date-window rows with crash_date missing (NULL dates cannot be assigned to requested years)", sum(r[4] for r in year_rows)),
    ("date-window rows with number_of_persons_killed missing (before death-count filter)", total[1]),
    ("date-window rows with impossible negative number_of_persons_killed (before death-count filter)", total[2]),
    ("date-window rows with zero number_of_persons_killed (valid nonfatal rows excluded from fatal population)", total[3]),
    ("fatal population rows: valid number_of_persons_killed >= 1", total[4]),
]

years_found = {r[0] for r in year_rows}
for year in range(2013, 2026):
    row = next((r for r in year_rows if r[0] == year), None)
    if row is None:
        facts.append((f"{year} date-window rows", 0))
        facts.append((f"{year} fatal population rows", 0))
        facts.append((f"{year} date coverage", "no rows"))
        continue
    facts.append((f"{year} date-window rows", row[1]))
    facts.append((f"{year} fatal population rows", row[8]))
    first_expected = f"{year}-01-01"
    last_expected = f"{year}-12-31"
    coverage = f"{row[2]} through {row[3]}"
    if str(row[2]) > first_expected or str(row[3]) < last_expected:
        coverage += " (partial year by observed min/max dates)"
    else:
        coverage += " (full year by observed min/max dates)"
    facts.append((f"{year} observed date coverage", coverage))

# The group variable is checked among population rows. The population filter
# itself guarantees that it is present, an integer, and at least one.
facts.extend([
    ("fatal population rows with missing number_of_persons_killed for grouping", 0),
    ("schema notes for number_of_persons_killed", "INTEGER: empty strings and unknown words cannot occur; negative counts treated as impossible"),
    ("default-value handling", "zero is a valid nonfatal count, excluded by the fatal-population filter"),
    ("year coverage method", "min/max observed crash_date within each calendar year; internal date gaps were not assessed"),
])

for option_id in (1, 2):
    path = OUT / f"check_{option_id}.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
