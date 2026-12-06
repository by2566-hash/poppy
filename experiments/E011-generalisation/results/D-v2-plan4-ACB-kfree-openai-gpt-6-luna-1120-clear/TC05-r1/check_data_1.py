import csv
import duckdb
from datetime import date

con = duckdb.connect()
con.execute("CREATE VIEW crashes AS SELECT crash_date, number_of_persons_injured FROM read_parquet('data/crashes.parquet')")

rows = con.execute("""
    SELECT year(crash_date) AS yr,
           count(*) AS population_rows,
           count(*) FILTER (WHERE number_of_persons_injured IS NULL) AS missing_injury_count_rows,
           min(crash_date) AS first_date,
           max(crash_date) AS last_date
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY yr
    ORDER BY yr
""").fetchall()
null_dates = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]

facts = [
    ("scope", "Crash rows dated 2013-01-01 through 2025-12-31 inclusive; crash_date grouped as years."),
    ("null_crash_date_rows_in_file", str(null_dates)),
    ("weekday_group_missing_rows", "0 among dated population rows; weekday is derived from non-NULL crash_date."),
    ("weekday_group_default_or_impossible_rows", "0; weekday is derived from a valid DATE and output uses Monday through Sunday."),
]
seen_years = {int(r[0]) for r in rows}
for yr in range(2013, 2026):
    r = next((item for item in rows if int(item[0]) == yr), None)
    if r is None:
        facts.extend([
            (f"year_{yr}_population_rows", "0"),
            (f"year_{yr}_missing_number_of_persons_injured_rows", "0"),
            (f"year_{yr}_date_coverage", "No dated crash rows"),
        ])
        continue
    _, count, missing, first, last = r
    facts.extend([
        (f"year_{yr}_population_rows", str(count)),
        (f"year_{yr}_missing_number_of_persons_injured_rows", str(missing)),
        (f"year_{yr}_date_coverage", f"{first.isoformat()} through {last.isoformat()}"),
    ])
    expected_first = date(yr, 1, 1)
    expected_last = date(yr, 12, 31)
    if first > expected_first or last < expected_last:
        facts.append((f"year_{yr}_partial_coverage", f"Partial observed span; expected {expected_first.isoformat()} through {expected_last.isoformat()}."))
    else:
        facts.append((f"year_{yr}_partial_coverage", "No partial-year boundary indicated by observed first and last dates."))

with open("out/check_1.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)

print(f"Wrote out/check_1.csv ({len(facts)} facts)")
