import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
UNKNOWN_CROSS_STREET = (
    "", "UNKNOWN", "UNKN", "UNKNWN", "UNSPECIFIED", "N/A", "NA", "NAN",
    "NONE", "NULL", "MISSING", "NO DATA", "NO INFORMATION", "NO CROSS STREET",
    "NO CROSS STREET PROVIDED", "NOT AVAILABLE", "NOT PROVIDED", "NOT REPORTED",
    "NOT KNOWN", "NOT APPLICABLE", "-", "0",
)

con = duckdb.connect()
data_literal = str(DATA).replace("'", "''")

for plan_id in (1, 2):
    include_outcomes = plan_id == 2
    selected_columns = "crash_date, cross_street_name"
    if include_outcomes:
        selected_columns += ", number_of_persons_injured, number_of_persons_killed"
    con.execute("CREATE OR REPLACE VIEW crashes AS SELECT " + selected_columns +
                " FROM read_parquet('" + data_literal + "')")
    facts = []

    def add(fact, value):
        facts.append((fact, str(value)))

    outcome_check_columns = ""
    if include_outcomes:
        outcome_check_columns = """,
               COUNT(*) FILTER (WHERE number_of_persons_injured IS NULL) AS injury_missing,
               COUNT(*) FILTER (WHERE number_of_persons_killed IS NULL) AS death_missing"""
    else:
        outcome_check_columns = ", 0 AS injury_missing, 0 AS death_missing"

    yearly = con.execute(f"""
        SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
               COUNT(*) AS rows,
               MIN(crash_date) AS first_date,
               MAX(crash_date) AS last_date,
               COUNT(*) FILTER (WHERE cross_street_name IS NULL
                 OR UPPER(TRIM(cross_street_name)) IN ({",".join("?" for _ in UNKNOWN_CROSS_STREET)})) AS cross_missing
               {outcome_check_columns}
        FROM crashes
        WHERE crash_date IS NOT NULL
        GROUP BY year ORDER BY year
    """, [*UNKNOWN_CROSS_STREET]).fetchall()

    total = con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date IS NOT NULL").fetchone()[0]
    add("population_rows_all_years", total)
    add("population_rows_with_null_crash_date_not_in_years", con.execute(
        "SELECT COUNT(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0])
    add("years_covered", ", ".join(str(row[0]) for row in yearly))

    for year, count, first_date, last_date, cross_missing, injury_missing, death_missing in yearly:
        add(f"rows_{year}", count)
        add(f"date_range_{year}", f"{first_date} through {last_date}")
        full_year = first_date.year == year and first_date.month == 1 and first_date.day == 1 and last_date.year == year and last_date.month == 12 and last_date.day == 31
        add(f"calendar_year_coverage_{year}", "full observed calendar endpoints" if full_year else "partial at one or both calendar-year endpoints")
        add(f"cross_street_missing_unknown_or_default_rows_{year}", cross_missing)
        add(f"cross_street_missing_unknown_or_default_share_{year}", f"{cross_missing / count:.6%}" if count else "not applicable")
        if include_outcomes:
            add(f"number_of_persons_injured_missing_rows_{year}", injury_missing)
            add(f"number_of_persons_killed_missing_rows_{year}", death_missing)
            either_missing_year = con.execute("""
                SELECT COUNT(*) FROM crashes
                WHERE EXTRACT(YEAR FROM crash_date)::INTEGER = ?
                  AND (number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL)
            """, [year]).fetchone()[0]
            add(f"rows_missing_either_injury_or_death_total_{year}", either_missing_year)
            add(f"rows_retained_after_outcome_completeness_filter_{year}", count - either_missing_year)

    full_years = [row[0] for row in yearly if row[1] and
                  row[2].year == row[0] and row[2].month == 1 and row[2].day == 1 and
                  row[3].year == row[0] and row[3].month == 12 and row[3].day == 31]
    if full_years:
        start_year, end_year = min(full_years), max(full_years)
        add("full_calendar_years_for_final_plan", f"{start_year}-{end_year}")
        selected = [row for row in yearly if row[0] in full_years]
        full_rows = sum(row[1] for row in selected)
        full_cross_missing = sum(row[4] for row in selected)
        add("final_plan_population_rows_full_calendar_years", full_rows)
        add("cross_street_missing_unknown_or_default_rows_full_calendar_years", full_cross_missing)
        add("cross_street_missing_unknown_or_default_share_full_calendar_years", f"{full_cross_missing / full_rows:.6%}" if full_rows else "not applicable")
        if include_outcomes:
            full_injury_missing = sum(row[5] for row in selected)
            full_death_missing = sum(row[6] for row in selected)
            either_missing = con.execute("""
                SELECT COUNT(*) FROM crashes
                WHERE crash_date >= ? AND crash_date < ?
                  AND (number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL)
            """, [f"{start_year}-01-01", f"{end_year + 1}-01-01"]).fetchone()[0]
            both_missing = con.execute("""
                SELECT COUNT(*) FROM crashes
                WHERE crash_date >= ? AND crash_date < ?
                  AND number_of_persons_injured IS NULL AND number_of_persons_killed IS NULL
            """, [f"{start_year}-01-01", f"{end_year + 1}-01-01"]).fetchone()[0]
            add("number_of_persons_injured_missing_rows_full_calendar_years", full_injury_missing)
            add("number_of_persons_killed_missing_rows_full_calendar_years", full_death_missing)
            add("rows_missing_either_injury_or_death_total_full_calendar_years", either_missing)
            add("rows_missing_both_injury_and_death_totals_full_calendar_years", both_missing)
            add("rows_retained_after_outcome_completeness_filter_full_calendar_years", full_rows - either_missing)
            add("outcome_missing_rows_excluded_share_full_calendar_years", f"{either_missing / full_rows:.6%}" if full_rows else "not applicable")

    cross_total = con.execute("""
        SELECT COUNT(*) FILTER (WHERE cross_street_name IS NULL
          OR UPPER(TRIM(cross_street_name)) IN (""" + ",".join("?" for _ in UNKNOWN_CROSS_STREET) + """))
        FROM crashes WHERE crash_date IS NOT NULL
    """, [*UNKNOWN_CROSS_STREET]).fetchone()[0]
    add("cross_street_missing_unknown_or_default_rows_all_years", cross_total)
    add("cross_street_missing_unknown_or_default_share_all_years", f"{cross_total / total:.6%}" if total else "not applicable")
    if include_outcomes:
        for col in ("number_of_persons_injured", "number_of_persons_killed"):
            missing = con.execute(f"SELECT COUNT(*) FROM crashes WHERE crash_date IS NOT NULL AND {col} IS NULL").fetchone()[0]
            add(f"{col}_missing_rows_all_years", missing)
            add(f"{col}_missing_share_all_years", f"{missing / total:.6%}" if total else "not applicable")

    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
