import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
con = duckdb.connect()
data_literal = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, crash_time, number_of_persons_injured, number_of_persons_killed FROM read_parquet('{data_literal}')")

year_rows = con.execute("""
    SELECT year(crash_date) AS yr,
           count(*) AS rows_total,
           min(crash_date) AS first_date,
           max(crash_date) AS last_date,
           count(*) FILTER (WHERE crash_time IS NULL) AS missing_time,
           count(*) FILTER (WHERE crash_time = TIME '00:00:00') AS midnight_time,
           count(*) FILTER (WHERE crash_time >= TIME '07:00:00' AND crash_time < TIME '10:00:00'
                              OR crash_time >= TIME '16:00:00' AND crash_time < TIME '19:00:00') AS rush_rows,
           count(*) FILTER (WHERE (crash_time >= TIME '07:00:00' AND crash_time < TIME '10:00:00'
                                    OR crash_time >= TIME '16:00:00' AND crash_time < TIME '19:00:00')
                             AND number_of_persons_injured IS NULL) AS rush_missing_injured,
           count(*) FILTER (WHERE (crash_time >= TIME '07:00:00' AND crash_time < TIME '10:00:00'
                                    OR crash_time >= TIME '16:00:00' AND crash_time < TIME '19:00:00')
                             AND number_of_persons_killed IS NULL) AS rush_missing_killed,
           count(*) FILTER (WHERE (crash_time >= TIME '07:00:00' AND crash_time < TIME '10:00:00'
                                    OR crash_time >= TIME '16:00:00' AND crash_time < TIME '19:00:00')
                             AND (number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL)) AS rush_missing_either
    FROM crashes
    WHERE crash_date IS NOT NULL
    GROUP BY yr
    ORDER BY yr
""").fetchall()

missing_date = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
date_sentinels = con.execute("""
    SELECT count(*) FILTER (WHERE crash_date = DATE '1900-01-01') AS year_1900,
           count(*) FILTER (WHERE crash_date = DATE '1970-01-01') AS unix_epoch,
           count(*) FILTER (WHERE crash_date = DATE '0001-01-01') AS minimum_date
    FROM crashes
""").fetchone()
facts = [
    ("rows_with_missing_crash_date_unassignable_to_year", missing_date),
    ("crash_date_1900_01_01_sentinel_rows", date_sentinels[0]),
    ("crash_date_1970_01_01_sentinel_rows", date_sentinels[1]),
    ("crash_date_0001_01_01_sentinel_rows", date_sentinels[2]),
    ("calendar_years_with_dates", ",".join(str(r[0]) for r in year_rows)),
]

for yr, total, first, last, missing_time, midnight, rush, miss_inj, miss_kill, miss_either in year_rows:
    year = int(yr)
    facts.extend([
        (f"{year}_all_rows_in_year", total),
        (f"{year}_date_coverage_min_to_max", f"{first} through {last}"),
        (f"{year}_time_missing_before_rush_filter", missing_time),
        (f"{year}_time_at_midnight_before_rush_filter", midnight),
        (f"{year}_rush_hour_population_rows", rush),
        (f"{year}_rush_rows_missing_persons_injured", miss_inj),
        (f"{year}_rush_rows_missing_persons_killed", miss_kill),
        (f"{year}_rush_rows_missing_either_outcome_count", miss_either),
    ])

complete_year_rows = [r for r in year_rows if int(r[0]) in range(2013, 2026)]
usable = [(int(r[0]), int(r[6]) - int(r[9])) for r in complete_year_rows]
facts.append(("final_years_with_complete_calendar_coverage", "2013-2025"))
for year, rows in usable:
    facts.append((f"{year}_final_population_rows_after_missing_outcomes_excluded", rows))
changes = [(abs(usable[i][1] - usable[i - 1][1]), usable[i - 1][0], usable[i][0], usable[i - 1][1], usable[i][1]) for i in range(1, len(usable))]
largest = max(changes)
facts.append(("largest_adjacent_year_change_in_final_denominator", f"{largest[1]} to {largest[2]}: {largest[3]} to {largest[4]} rows; absolute change {largest[0]}"))

for index in (1, 2):
    with (OUT / f"check_{index}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
