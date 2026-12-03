import csv
import duckdb

DATA = "data/crashes.parquet"
FACTOR_COLUMNS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]

con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{DATA}')")

for option_id in (1, 2):
    facts = []

    def add(fact, value):
        facts.append((fact, str(value)))

    # The analysis population is rows dated in 2013 or later. Rows with no
    # date cannot be assigned to one of those years and are recorded separately.
    add("rows with missing crash_date in entire file", con.execute(
        "SELECT COUNT(*) FROM crashes WHERE crash_date IS NULL"
    ).fetchone()[0])
    add("rows dated 2013 or later, including any partial latest year", con.execute(
        "SELECT COUNT(*) FROM crashes WHERE crash_date >= DATE '2013-01-01'"
    ).fetchone()[0])

    yearly = con.execute("""
        SELECT YEAR(crash_date) AS year, COUNT(*) AS rows,
               MIN(crash_date) AS first_date, MAX(crash_date) AS last_date
        FROM crashes
        WHERE crash_date >= DATE '2013-01-01'
        GROUP BY YEAR(crash_date)
        ORDER BY year
    """).fetchall()
    complete_years = []
    for year, rows, first_date, last_date in yearly:
        add(f"rows dated in {year}", rows)
        add(f"first observed date, {year}", first_date)
        add(f"last observed date, {year}", last_date)
        partial = first_date.year != year or last_date.year != year or (
            first_date.month != 1 or first_date.day != 1
        ) or (last_date.month != 12 or last_date.day != 31)
        add(f"year {year} covered only in part (observed range does not span Jan 1-Dec 31)", partial)
        if not partial:
            complete_years.append(year)

    # The final trend uses full calendar years only, excluding a partial
    # leading/trailing year; the queried file begins in 2013 for this plan.
    final_years = [year for year in complete_years if year >= 2013]
    last_complete_year = max(final_years)
    final_end = f"{last_complete_year}-12-31"
    final_rows = con.execute(
        f"SELECT COUNT(*) FROM crashes WHERE crash_date >= DATE '2013-01-01' AND crash_date <= DATE '{final_end}'"
    ).fetchone()[0]
    add(f"rows in final full-year analysis population (2013-{last_complete_year})", final_rows)

    # Check each contributing-factor field on all rows in the years before
    # applying the Unsafe Speed filter. Unknown/unspecified/blank values are
    # unavailable; Unspecified is also counted separately as a default code.
    for column in FACTOR_COLUMNS:
        missing = con.execute(f"""
            SELECT COUNT(*) FROM crashes
            WHERE crash_date >= DATE '2013-01-01' AND crash_date <= DATE '{final_end}'
              AND ({column} IS NULL OR TRIM({column}) = '' OR
                   UPPER(TRIM({column})) IN
                   ('UNKNOWN', 'UNSPECIFIED', 'N/A', 'NA', 'NOT APPLICABLE', 'NOT REPORTED'))
        """).fetchone()[0]
        unspecified = con.execute(f"""
            SELECT COUNT(*) FROM crashes
            WHERE crash_date >= DATE '2013-01-01' AND crash_date <= DATE '{final_end}'
              AND UPPER(TRIM({column})) = 'UNSPECIFIED'
        """).fetchone()[0]
        numeric_codes = con.execute(f"""
            SELECT COUNT(*) FROM crashes
            WHERE crash_date >= DATE '2013-01-01' AND crash_date <= DATE '{final_end}'
              AND TRIM({column}) IN ('1', '80')
        """).fetchone()[0]
        add(f"{column}: unavailable values (NULL, blank, unknown/not reported variants) among final full-year rows before factor filter", missing)
        add(f"{column}: Unspecified default-code rows among final full-year rows before factor filter", unspecified)
        add(f"{column}: impossible numeric factor-code values ('1' or '80') among final full-year rows before factor filter", numeric_codes)

    with open(f"out/check_{option_id}.csv", "w", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

con.close()
