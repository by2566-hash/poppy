import csv
import os

import duckdb


DATA = "data/crashes.parquet"
OUT = "out"


def add(rows, fact, value):
    rows.append({"fact": fact, "value": str(value)})


con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, number_of_persons_killed FROM read_parquet('{DATA}')")
years = [r[0] for r in con.execute("""
    SELECT DISTINCT year(crash_date) AS yr
    FROM crashes WHERE crash_date IS NOT NULL ORDER BY yr
""").fetchall()]
overall = con.execute("""
    SELECT count(*) AS total_rows,
           count(*) FILTER (WHERE crash_date IS NULL) AS missing_dates,
           min(crash_date), max(crash_date)
    FROM crashes
""").fetchone()

for plan_id in (1, 2):
    facts = []
    add(facts, "file_rows (date and fatality fields only)", overall[0])
    add(facts, "rows with missing crash_date; year cannot be assigned", overall[1])
    add(facts, "overall crash_date minimum", overall[2])
    add(facts, "overall crash_date maximum", overall[3])
    add(facts, "years represented by non-missing crash_date", ", ".join(map(str, years)))

    suspect_dates = ["1900-01-01", "1970-01-01", "0001-01-01"]
    for sentinel in suspect_dates:
        n = con.execute("SELECT count(*) FROM crashes WHERE crash_date = ?::DATE", [sentinel]).fetchone()[0]
        add(facts, f"crash_date rows at possible default {sentinel}", n)

    per_year = con.execute("""
        SELECT year(crash_date) AS yr,
               count(*) AS all_year_rows,
               count(*) FILTER (WHERE month(crash_date) BETWEEN 1 AND 6) AS jan_jun_rows_before_outcome_filter,
               count(*) FILTER (WHERE number_of_persons_killed IS NULL) AS missing_killed_rows_in_year,
               count(*) FILTER (WHERE month(crash_date) BETWEEN 1 AND 6
                                  AND number_of_persons_killed IS NULL) AS missing_killed_rows_jan_jun,
               count(*) FILTER (WHERE month(crash_date) BETWEEN 1 AND 6
                                  AND number_of_persons_killed IS NOT NULL) AS population_rows,
               min(crash_date) AS first_date,
               max(crash_date) AS last_date
        FROM crashes
        WHERE crash_date IS NOT NULL
        GROUP BY yr ORDER BY yr
    """).fetchall()

    for row in per_year:
        yr, all_n, jan_jun_n, miss_n, miss_jj, pop_n, first_date, last_date = row
        add(facts, f"{yr} all rows with a date in year", all_n)
        add(facts, f"{yr} crash_date missing rows among rows assigned to year", 0)
        add(facts, f"{yr} crash_date missing share among rows assigned to year", "0.00000000")
        add(facts, f"{yr} rows dated January-June before fatality-missing filter", jan_jun_n)
        add(facts, f"{yr} plan population rows (January-June, known killed count)", pop_n)
        add(facts, f"{yr} number_of_persons_killed missing across year (filter check before filter)", miss_n)
        add(facts, f"{yr} number_of_persons_killed missing share across year", f"{miss_n / all_n:.8f}" if all_n else "NA")
        add(facts, f"{yr} number_of_persons_killed missing in January-June", miss_jj)
        add(facts, f"{yr} number_of_persons_killed missing share in January-June before filter", f"{miss_jj / jan_jun_n:.8f}" if jan_jun_n else "NA")
        add(facts, f"{yr} crash_date range", f"{first_date} to {last_date}")
        partial = []
        if first_date.year == yr and (first_date.month, first_date.day) > (1, 1):
            partial.append("year starts after Jan 1 in file")
        if last_date.year == yr and (last_date.month, last_date.day) < (6, 30):
            partial.append("file ends before Jun 30")
        add(facts, f"{yr} first-half coverage limitation indicated by file bounds", "; ".join(partial) if partial else "bounds span Jan 1 through Jun 30 (does not prove every day is complete)")

        month_rows = con.execute("""
            SELECT month(crash_date), count(*)
            FROM crashes
            WHERE year(crash_date) = ? AND month(crash_date) BETWEEN 1 AND 6
              AND number_of_persons_killed IS NOT NULL
            GROUP BY 1 ORDER BY 1
        """, [yr]).fetchall()
        for month, n in month_rows:
            add(facts, f"{yr} population rows selected by crash_date month={month}", n)
        for month in range(1, 7):
            if month not in {m for m, _ in month_rows}:
                add(facts, f"{yr} population rows selected by crash_date month={month}", 0)

    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, f"check_{plan_id}.csv"), "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(facts)
