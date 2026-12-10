import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent
VEHICLE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = ["unknown", "unspecified", "not known", "not reported", "n/a", "na", "null", "none"]
FINAL_YEARS = (2013, 2025)


def sql_string(value):
    return "'" + value.replace("'", "''") + "'"


def check(option_id, share=False):
    con = duckdb.connect()
    data_path = str(DATA).replace("'", "''")
    con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{data_path}')")
    codes = ", ".join(f'"{col}"' for col in VEHICLE_COLS)
    unknown_sql = ", ".join(map(sql_string, UNKNOWN))
    valid_code_exprs = [
        f"(\"{col}\" IS NOT NULL AND trim(\"{col}\") <> '' AND lower(trim(\"{col}\")) NOT IN ({unknown_sql}))"
        for col in VEHICLE_COLS
    ]
    valid_count = " + ".join(f"CASE WHEN {expr} THEN 1 ELSE 0 END" for expr in valid_code_exprs)
    valid_any = f"({valid_count}) >= 1"
    valid_multi = f"({valid_count}) >= 2"
    base = f"crash_date IS NOT NULL AND year(crash_date) BETWEEN {FINAL_YEARS[0]} AND {FINAL_YEARS[1]}"
    # First and last observed dates, by calendar year, are coverage checks rather than outcome summaries.
    year_rows = con.execute(
        f"SELECT year(crash_date) AS yr, count(*) AS rows, min(crash_date) AS first_date, "
        f"max(crash_date) AS last_date FROM crashes WHERE crash_date IS NOT NULL GROUP BY yr ORDER BY yr"
    ).fetchall()
    all_rows = con.execute("SELECT count(*) FROM crashes").fetchone()[0]
    null_dates = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
    selected_rows = []
    for year, count, first_date, last_date in year_rows:
        selected_rows.append((year, count, first_date, last_date))

    facts = []
    add = facts.append
    add(("all_file_rows", all_rows))
    add(("rows_with_missing_crash_date_excluded_from_yearly_analysis", null_dates))
    add(("year_range_with_nonmissing_crash_date", f"{year_rows[0][0]}-{year_rows[-1][0]}" if year_rows else "none"))
    add(("final_plan_year_range", f"{FINAL_YEARS[0]}-{FINAL_YEARS[1]}"))
    for year, count, first_date, last_date in selected_rows:
        if year not in range(FINAL_YEARS[0], FINAL_YEARS[1] + 1):
            add((f"year_{year}_rows_excluded_as_partial_calendar_year", count))
            add((f"year_{year}_excluded_observed_date_coverage", f"{first_date} through {last_date}"))
    for year, count, first_date, last_date in selected_rows:
        if year not in range(FINAL_YEARS[0], FINAL_YEARS[1] + 1):
            continue
        add((f"year_{year}_rows_before_vehicle_code_filter", count))
        add((f"year_{year}_observed_date_coverage", f"{first_date} through {last_date}"))
        add((f"year_{year}_is_partial_calendar_year", str(first_date.month != 1 or first_date.day != 1 or last_date.month != 12 or last_date.day != 31).lower()))

    if share:
        for year, _, _, _ in selected_rows:
            if year not in range(FINAL_YEARS[0], FINAL_YEARS[1] + 1):
                continue
            eligible = con.execute(
                f"SELECT count(*) FROM crashes WHERE year(crash_date) = ? AND {base} AND {valid_any}", [year]
            ).fetchone()[0]
            add((f"year_{year}_final_population_rows_with_at_least_one_recognized_code", eligible))
        final_population = con.execute(
            f"SELECT count(*) FROM crashes WHERE {base} AND {valid_any}"
        ).fetchone()[0]
        add(("final_population_rows_with_at_least_one_recognized_code", final_population))
        no_code_rows = con.execute(
            f"SELECT count(*) FROM crashes WHERE {base} AND NOT {valid_any}"
        ).fetchone()[0]
        add(("final_plan_rows_with_no_recognized_vehicle_codes_excluded_from_denominator", no_code_rows))
        add(("final_plan_share_with_no_recognized_vehicle_codes_excluded_from_denominator", f"{no_code_rows / (no_code_rows + final_population):.6f}"))
    else:
        final_population = con.execute(f"SELECT count(*) FROM crashes WHERE {base}").fetchone()[0]
        add(("final_population_rows_with_nonmissing_crash_date", final_population))

    # Vehicle code coverage is checked on all dated rows in the final plan years, before any code-based filter.
    for col, valid_expr in zip(VEHICLE_COLS, valid_code_exprs):
        missing = con.execute(
            f"SELECT count(*) FROM crashes WHERE {base} AND NOT {valid_expr}"
        ).fetchone()[0]
        unknown = con.execute(
            f'SELECT count(*) FROM crashes WHERE {base} AND lower(trim(coalesce("{col}", \'\'))) IN ({unknown_sql})'
        ).fetchone()[0]
        nulls = con.execute(f'SELECT count(*) FROM crashes WHERE {base} AND "{col}" IS NULL').fetchone()[0]
        blanks = con.execute(f'SELECT count(*) FROM crashes WHERE {base} AND "{col}" IS NOT NULL AND trim("{col}") = \'\'').fetchone()[0]
        add((f"{col}_rows_missing_or_unknown_among_dated_crashes", missing))
        add((f"{col}_share_missing_or_unknown_among_dated_crashes", f"{missing / con.execute(f'SELECT count(*) FROM crashes WHERE {base}').fetchone()[0]:.6f}"))
        add((f"{col}_rows_NULL_among_dated_crashes", nulls))
        add((f"{col}_rows_blank_among_dated_crashes", blanks))
        add((f"{col}_rows_unknown_placeholder_among_dated_crashes", unknown))
        add((f"{col}_impossible_or_default_value_check", "VARCHAR field: no numeric default/impossible-value rule defined; no external vehicle-code dictionary in supplied description"))

    # The crash_date column is the only grouping/filtering field. NULL dates are counted above;
    # DATE typing prevents malformed/impossible dates from being represented as valid dates.
    add(("crash_date_impossible_value_check", "DATE-typed column; malformed dates cannot be represented; NULL dates counted separately"))
    path = OUT / f"check_{option_id}.csv"
    with path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
    con.close()


check(1, share=False)
check(2, share=True)
