from pathlib import Path
import csv
import duckdb

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
PARQUET = ROOT / "data" / "crashes.parquet"
YEARS = range(2013, 2026)

con = duckdb.connect()
parquet_path = str(PARQUET).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{parquet_path}')")

year_rows = con.execute(
    """
    SELECT year(crash_date) AS yr, count(*) AS n,
           min(crash_date) AS first_date, max(crash_date) AS last_date
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY yr ORDER BY yr
    """
).fetchall()
by_year = {int(row[0]): row for row in year_rows}

def add(rows, fact, value):
    rows.append((fact, str(value)))

for option in (1, 2):
    facts = []
    add(facts, "planned calendar years", "2013-2025 inclusive")
    add(facts, "crashes with crash_date in planned years", sum(int(r[1]) for r in year_rows))
    for year in YEARS:
        n = int(by_year[year][1]) if year in by_year else 0
        first = by_year[year][2] if year in by_year else None
        last = by_year[year][3] if year in by_year else None
        add(facts, f"base crash rows in {year}", n)
        add(facts, f"crash_date coverage in {year}", f"{first or 'none'} through {last or 'none'}")
        add(facts, f"year {year} is partial", "yes" if n and (first.year != year or last.year != year or first.month != 1 or first.day != 1 or last.month != 12 or last.day != 31) else ("no" if n else "no rows"))

    if option == 1:
        # The summed outcome is checked only for missing/impossible rows, never by its value.
        outcome = con.execute(
            """
            SELECT year(crash_date) AS yr,
                   count(*) FILTER (WHERE number_of_pedestrians_killed IS NULL OR number_of_pedestrians_killed < 0) AS missing_or_impossible
            FROM crashes
            WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
            GROUP BY yr ORDER BY yr
            """
        ).fetchall()
        outcome_by_year = {int(r[0]): int(r[1]) for r in outcome}
        for year in YEARS:
            add(facts, f"rows with missing/impossible number_of_pedestrians_killed in {year}", outcome_by_year.get(year, 0))
        add(facts, "number_of_pedestrians_killed missing forms", "NULL; integer column has no empty-string or unknown-word representation; negative counts treated as impossible")
        add(facts, "number_of_pedestrians_killed piled-up default check", "Not counted by value: this is the summed outcome, and the required check is missing/impossible rows only")
    else:
        filter_check = con.execute(
            """
            SELECT year(crash_date) AS yr,
                   count(*) AS base_rows,
                   count(*) FILTER (WHERE number_of_pedestrians_killed IS NULL OR number_of_pedestrians_killed < 0) AS missing_or_impossible,
                   count(*) FILTER (WHERE number_of_pedestrians_killed = 0) AS zero,
                   count(*) FILTER (WHERE number_of_pedestrians_killed > 0) AS selected_positive,
                   count(*) FILTER (WHERE number_of_pedestrians_killed IS NULL) AS null_rows,
                   count(*) FILTER (WHERE number_of_pedestrians_killed < 0) AS impossible_negative_rows
            FROM crashes
            WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
            GROUP BY yr ORDER BY yr
            """
        ).fetchall()
        filter_by_year = {int(r[0]): r[1:] for r in filter_check}
        selected_by_year = {}
        for year in YEARS:
            item = filter_by_year.get(year, (0, 0, 0, 0, 0, 0))
            base, missing_bad, zero, positive, nulls, negatives = map(int, item)
            selected_by_year[year] = positive
            share = f"{missing_bad / base:.8%}" if base else "n/a"
            add(facts, f"number_of_pedestrians_killed missing/impossible share in {year}", share)
            add(facts, f"number_of_pedestrians_killed missing/impossible rows in {year}", missing_bad)
            add(facts, f"number_of_pedestrians_killed = 0 rows in {year}", zero)
            add(facts, f"number_of_pedestrians_killed > 0 selected rows in {year}", positive)
            add(facts, f"number_of_pedestrians_killed NULL rows in {year}", nulls)
            add(facts, f"number_of_pedestrians_killed negative impossible rows in {year}", negatives)
        add(facts, "number_of_pedestrians_killed storage/missing forms", "INTEGER column: NULL is missing; no empty-string or unknown-word representation; negative values are impossible and treated as missing")
        add(facts, "number_of_pedestrians_killed default-value interpretation", "Zero is a valid no-pedestrian-death count, not missing; zero rows are shown separately from selected positive rows")
        add(facts, "final filtered population rows in planned years", sum(selected_by_year.values()))
        for year in YEARS:
            add(facts, f"final filtered population rows in {year}", selected_by_year[year])
        for year in range(2013, 2025):
            delta = int(by_year.get(year + 1, (None, 0))[1]) - int(by_year.get(year, (None, 0))[1])
            add(facts, f"change in all crash denominator rows {year} to {year + 1}", delta)
        for year in range(2013, 2025):
            delta = selected_by_year[year + 1] - selected_by_year[year]
            add(facts, f"change in final filtered population rows {year} to {year + 1}", delta)

    with (OUT / f"check_{option}.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

con.close()
