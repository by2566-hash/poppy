import csv
import duckdb

SOURCE = "data/crashes.parquet"
YEARS = range(2013, 2026)

for option_id, outcome_col in (
    (1, None),
    (2, "number_of_persons_injured"),
    (3, "number_of_persons_killed"),
):
    facts = []

    def add(fact, value):
        facts.append((fact, str(value)))

    # A NULL date cannot be assigned to one of the plan's calendar years;
    # count missing dates over the file to expose rows dropped by the filter.
    date_missing = duckdb.sql(
        f"SELECT count(*) FILTER (WHERE crash_date IS NULL) FROM read_parquet('{SOURCE}')"
    ).fetchone()[0]
    date_default = duckdb.sql(
        f"""
        SELECT count(*) FROM read_parquet('{SOURCE}')
        WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
          AND crash_date IN (DATE '1900-01-01', DATE '1970-01-01')
        """
    ).fetchone()[0]
    add("crash_date missing rows in full file (cannot assign to plan years)", date_missing)
    add("crash_date rows at checked default dates 1900-01-01 or 1970-01-01 within target-year window", date_default)

    date_rows = duckdb.sql(
        f"""
        SELECT year(crash_date) AS yr, count(*) AS n,
               min(crash_date) AS first_date, max(crash_date) AS last_date
        FROM read_parquet('{SOURCE}')
        WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
        GROUP BY yr ORDER BY yr
        """
    ).fetchall()
    counts = {int(y): int(n) for y, n, _, _ in date_rows}
    bounds = {int(y): (str(first), str(last)) for y, _, first, last in date_rows}
    for year in YEARS:
        n = counts.get(year, 0)
        add(f"eligible crash rows in {year}", n)
        first, last = bounds.get(year, ("none", "none"))
        add(f"crash_date coverage bounds in {year}", f"{first} through {last}")
        add(f"crash_date missing share among rows assigned to {year}", "0/0 (no rows)" if n == 0 else "0/" + str(n))

    # Check only missingness of the summed outcome; never inspect its value distribution here.
    if outcome_col:
        for year in YEARS:
            n = duckdb.sql(
                f"""
                SELECT count(*) FILTER (WHERE {outcome_col} IS NULL)
                FROM read_parquet('{SOURCE}')
                WHERE crash_date >= DATE '{year}-01-01' AND crash_date < DATE '{year + 1}-01-01'
                """
            ).fetchone()[0]
            add(f"{outcome_col} missing rows in eligible crashes in {year}", n)
        total_missing = sum(
            int(value)
            for fact, value in facts
            if fact.startswith(f"{outcome_col} missing rows in eligible crashes")
        )
        add(f"{outcome_col} missing rows in eligible crashes across 2013-2025", total_missing)

    with open(f"out/check_{option_id}.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
