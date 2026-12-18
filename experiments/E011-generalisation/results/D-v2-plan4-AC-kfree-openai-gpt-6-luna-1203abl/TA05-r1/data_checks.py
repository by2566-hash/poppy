import csv
from pathlib import Path

import duckdb


DATA = Path("data/crashes.parquet")
OUT = Path("out")
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
MISSING_TEXT = {"", "UNKNOWN", "UNSPECIFIED", "NOT REPORTED", "NOT PROVIDED", "N/A", "N?A", "NA", "NULL", "NONE", "-"}
DEFAULT_TEXT = {"OTHER", "OTHER VEHICLE", "0", "00", "000", "0000", "00000", "999", "9999", "99999", ".", "?", "X"}


def write_check(option_id, outcome_column):
    con = duckdb.connect()
    con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{DATA.as_posix()}')")
    facts = []

    total_rows = con.execute("SELECT COUNT(*) FROM crashes").fetchone()[0]
    facts.append(("rows_in_plan_population_all_years", total_rows))

    yearly = con.execute(
        """SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
                  COUNT(*) AS row_count,
                  MIN(crash_date) AS first_date,
                  MAX(crash_date) AS last_date
           FROM crashes
           WHERE crash_date IS NOT NULL
           GROUP BY year ORDER BY year"""
    ).fetchall()
    for year, count, first_date, last_date in yearly:
        facts.append((f"rows_in_plan_population_year_{year}", count))
        partial = first_date.month != 1 or first_date.day != 1 or last_date.month != 12 or last_date.day != 31
        facts.append((f"year_{year}_coverage", f"{'partial' if partial else 'full-calendar-boundaries'}; {first_date} through {last_date}"))
    null_dates = con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
    facts.append(("crash_date_missing_or_invalid", null_dates))

    for column in VEHICLE_COLUMNS:
        quoted = '"' + column + '"'
        rows = con.execute(
            f"""SELECT
                    COUNT(*) FILTER (WHERE {quoted} IS NULL OR UPPER(TRIM(CAST({quoted} AS VARCHAR))) IN (SELECT UNNEST(?))
                        OR REGEXP_MATCHES(UPPER(TRIM(CAST({quoted} AS VARCHAR))), '^(UNK|UKN|UNKN|UNKW|UNNKO|UNNOWN|UNLNO)( |$|,|\\.)')
                        OR REGEXP_MATCHES(TRIM(CAST({quoted} AS VARCHAR)), '^[0-9]+$')) AS missing,
                    COUNT(*) FILTER (WHERE UPPER(TRIM(CAST({quoted} AS VARCHAR))) IN (SELECT UNNEST(?))) AS defaulted
                FROM crashes""",
            [sorted(MISSING_TEXT), sorted(DEFAULT_TEXT)],
        ).fetchone()
        facts.append((f"{column}_missing_unknown_or_blank_rows", rows[0]))
        facts.append((f"{column}_default_or_placeholder_rows", rows[1]))

    outcome_missing = con.execute(
        f'SELECT COUNT(*) FROM crashes WHERE "{outcome_column}" IS NULL'
    ).fetchone()[0]
    facts.append((f"{outcome_column}_missing_rows", outcome_missing))

    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
    con.close()


if __name__ == "__main__":
    write_check(1, "number_of_persons_injured")
    write_check(2, "number_of_persons_killed")
