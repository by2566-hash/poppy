import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
SOURCE = ROOT / "data" / "crashes.parquet"
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = ("", "UNKNOWN", "UNK", "N/A", "NA", "NOT KNOWN", "NOT REPORTED", "UNSPECIFIED", "NULL", "NONE", "?")
DEFAULTS = ("OTHER", "UNSPECIFIED", "UNKNOWN", "N/A", "NOT REPORTED")
FINAL_YEARS = range(2013, 2026)


def main():
    con = duckdb.connect()
    cols = ["crash_date", "number_of_persons_killed", *TYPE_COLUMNS]
    select = ", ".join(f'"{c}"' for c in cols)
    source_sql = str(SOURCE).replace("'", "''")
    con.execute(f"CREATE TEMP VIEW crashes AS SELECT {select} FROM read_parquet('{source_sql}')")

    # The annual candidate population is every dated crash; vehicle type and
    # observed death-count eligibility are checked within that population.
    years = con.execute("""
        SELECT year(crash_date) AS yr, count(*) AS candidate_rows,
               min(crash_date) AS first_date, max(crash_date) AS last_date
        FROM crashes WHERE crash_date IS NOT NULL
        GROUP BY yr ORDER BY yr
    """).fetchall()

    truck_expr = " OR ".join(f"regexp_matches(coalesce({c}, ''), '(?i)truck')" for c in TYPE_COLUMNS)
    truck_rows = con.execute(f"""
        SELECT year(crash_date) AS yr, count(*) AS truck_rows,
               count(*) FILTER (WHERE number_of_persons_killed IS NULL) AS killed_missing
        FROM crashes
        WHERE crash_date IS NOT NULL AND ({truck_expr})
        GROUP BY yr ORDER BY yr
    """).fetchall()

    facts = []
    def add(name, value):
        facts.append((name, str(value)))

    total = sum(row[1] for row in years)
    add("candidate_rows_with_valid_crash_date", total)
    missing_dates = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
    add("crash_date_missing_rows_excluded_from_year_grouping", missing_dates)
    if years:
        add("observed_crash_date_range_in_candidate_population", f"{years[0][2]} through {years[-1][3]}")
        for yr, count, first, last in years:
            add(f"candidate_date_bounds_year_{yr}", f"{first} through {last}")
            if yr in (2012, 2026):
                add(f"year_{yr}_partial_year_flag_from_observed_bounds", "yes; first/last observed dates do not span Jan 1 through Dec 31")
            if yr in FINAL_YEARS:
                add(f"candidate_rows_year_{yr}", count)

    final_truck_rows = [row for row in truck_rows if row[0] in FINAL_YEARS]
    for yr, count, missing in final_truck_rows:
        add(f"truck_keyword_rows_year_{yr}", count)
        add(f"truck_keyword_rows_with_killed_value_missing_year_{yr}", missing)
    add("truck_keyword_rows_in_final_years", sum(row[1] for row in final_truck_rows))
    add("truck_keyword_rows_with_killed_value_missing_in_final_years", sum(row[2] for row in final_truck_rows))

    for col in TYPE_COLUMNS:
        missing_sql = f"{col} IS NULL OR upper(trim({col})) IN ({', '.join(repr(v) for v in UNKNOWN)})"
        default_sql = f"upper(trim({col})) IN ({', '.join(repr(v) for v in DEFAULTS)})"
        n_missing, n_default = con.execute(f"""
            SELECT count(*) FILTER (WHERE {missing_sql}), count(*) FILTER (WHERE {default_sql})
            FROM crashes WHERE crash_date IS NOT NULL AND year(crash_date) BETWEEN 2013 AND 2025
        """).fetchone()
        add(f"{col}_missing_or_unknown_rows_in_candidate_population", n_missing)
        add(f"{col}_default_or_other_rows_in_candidate_population", n_default)
        truck_n_missing, truck_n_default = con.execute(f"""
            SELECT count(*) FILTER (WHERE {missing_sql}), count(*) FILTER (WHERE {default_sql})
            FROM crashes WHERE crash_date IS NOT NULL AND year(crash_date) BETWEEN 2013 AND 2025 AND ({truck_expr})
        """).fetchone()
        add(f"{col}_missing_or_unknown_rows_in_truck_keyword_population", truck_n_missing)
        add(f"{col}_default_or_other_rows_in_truck_keyword_population", truck_n_default)

    # These facts apply to all three initial framings, which use the same
    # truck identification, calendar years, and fatality field.
    for plan_id in (1, 2, 3):
        path = OUT / f"check_{plan_id}.csv"
        with path.open("w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["fact", "value"])
            writer.writerows(facts)


if __name__ == "__main__":
    main()
