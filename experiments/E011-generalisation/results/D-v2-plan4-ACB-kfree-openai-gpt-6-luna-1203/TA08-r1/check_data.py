import duckdb
import pandas as pd
from pathlib import Path

path = "./data/crashes.parquet"
out = Path("./out")
con = duckdb.connect()
year_expr = "EXTRACT(year FROM crash_date)::INT"
table = f"read_parquet('{path}')"
coverage = con.execute(
    f"SELECT {year_expr} y, COUNT(*) n, MIN(crash_date) d0, MAX(crash_date) d1 "
    f"FROM {table} WHERE crash_date IS NOT NULL GROUP BY y ORDER BY y"
).fetchall()
null_dates = con.execute(
    f"SELECT COUNT(*) FROM {table} WHERE crash_date IS NULL"
).fetchone()[0]
full_years = set(range(2013, 2026))

for option_id, outcomes in [
    (1, []),
    (2, ["number_of_persons_injured", "number_of_persons_killed"]),
    (3, ["number_of_persons_killed"]),
]:
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    predicate = " AND ".join(f"{column} IS NOT NULL" for column in outcomes) or "TRUE"
    where = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
    count_before_filter = con.execute(
        f"SELECT COUNT(*) FROM {table} WHERE {where}"
    ).fetchone()[0]
    count_population = con.execute(
        f"SELECT COUNT(*) FROM {table} WHERE {where} AND {predicate}"
    ).fetchone()[0]
    add("Rows with valid date in final full-year window (2013-2025), before outcome-missing filters", count_before_filter)
    add("Rows in final plan population (2013-2025)", count_population)

    for year, count, first, last in coverage:
        if year in full_years:
            year_count = con.execute(
                f"SELECT COUNT(*) FROM {table} WHERE {year_expr} = {year} AND {predicate}"
            ).fetchone()[0]
            add(f"Rows in plan population, {year}", year_count)
    for year, count, first, last in coverage:
        if year not in full_years:
            add(f"Partial-year coverage: {year}", f"{count} rows; {first} through {last}")

    add("Rows with missing crash_date (file-wide; cannot be assigned a year)", null_dates)
    date_quality = con.execute(
        f"SELECT COUNT(*) FILTER (WHERE crash_date IS NULL), "
        f"COUNT(*) FILTER (WHERE crash_date IN (DATE '1900-01-01', DATE '1970-01-01', DATE '0001-01-01')), "
        f"COUNT(*) FILTER (WHERE EXTRACT(month FROM crash_date) NOT BETWEEN 1 AND 12), "
        f"COUNT(*) FILTER (WHERE CASE "
        f"WHEN EXTRACT(month FROM crash_date) IN (12, 1, 2) THEN 'Winter' "
        f"WHEN EXTRACT(month FROM crash_date) IN (3, 4, 5) THEN 'Spring' "
        f"WHEN EXTRACT(month FROM crash_date) IN (6, 7, 8) THEN 'Summer' "
        f"WHEN EXTRACT(month FROM crash_date) IN (9, 10, 11) THEN 'Fall' END IS NULL), "
        f"COUNT(*) FILTER (WHERE CASE "
        f"WHEN EXTRACT(month FROM crash_date) IN (12, 1, 2) THEN 'Winter' "
        f"WHEN EXTRACT(month FROM crash_date) IN (3, 4, 5) THEN 'Spring' "
        f"WHEN EXTRACT(month FROM crash_date) IN (6, 7, 8) THEN 'Summer' "
        f"WHEN EXTRACT(month FROM crash_date) IN (9, 10, 11) THEN 'Fall' END NOT IN ('Winter', 'Spring', 'Summer', 'Fall')) "
        f"FROM {table} WHERE {where}"
    ).fetchone()
    add("Missing crash_date within final full-year window", date_quality[0])
    add("Default-date values within final full-year window", date_quality[1])
    add("Invalid derived month values within final full-year window", date_quality[2])
    add("Missing derived season groups within final full-year window", date_quality[3])
    add("Impossible derived season groups within final full-year window", date_quality[4])

    for column in outcomes:
        missing = con.execute(
            f"SELECT COUNT(*) FROM {table} WHERE {where} AND {column} IS NULL"
        ).fetchone()[0]
        add(f"Rows with missing {column}, before its filter, 2013-2025", missing)
    if len(outcomes) > 1:
        either_missing = con.execute(
            f"SELECT COUNT(*) FROM {table} WHERE {where} "
            f"AND ({outcomes[0]} IS NULL OR {outcomes[1]} IS NULL)"
        ).fetchone()[0]
        add("Rows excluded for either outcome missingness filter, 2013-2025", either_missing)

    pd.DataFrame(facts).to_csv(out / f"check_{option_id}.csv", index=False)

print("year coverage:", [(y, n, str(d0), str(d1)) for y, n, d0, d1 in coverage])
print("null date rows:", null_dates)
