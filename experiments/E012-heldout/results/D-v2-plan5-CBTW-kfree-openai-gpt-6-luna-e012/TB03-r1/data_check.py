import csv
from pathlib import Path

import duckdb


BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data" / "crashes.parquet"
OUT = BASE / "out"
FIRST_YEAR, LAST_YEAR = 2013, 2025
PLACEHOLDERS = [
    "", "UNKNOWN", "UNK", "UNSPECIFIED", "NONE", "NULL", "NAN", "N/A",
    "NA", "NOT PROVIDED", "NOT AVAILABLE", "0", "-", "?",
]
data_path = str(DATA).replace("'", "''")
con = duckdb.connect()

# Coverage facts for the two edge years prompted the revised final plan to use
# complete calendar years only. These are coverage metadata, not outcome results.
coverage = con.execute(f"""
    SELECT year(crash_date) AS year, count(*) AS rows,
           min(crash_date) AS first_date, max(crash_date) AS last_date
    FROM read_parquet('{data_path}') WHERE crash_date IS NOT NULL
    GROUP BY year ORDER BY year
""").fetchall()

for plan_id in (1, 2, 3):
    outcome_cols = ", number_of_persons_injured, number_of_persons_killed" if plan_id in (2, 3) else ""
    con.execute(f"""
        CREATE OR REPLACE TEMP VIEW scope AS
        SELECT crash_date, cross_street_name{outcome_cols}
        FROM read_parquet('{data_path}')
        WHERE crash_date >= DATE '{FIRST_YEAR}-01-01'
          AND crash_date < DATE '{LAST_YEAR + 1}-01-01'
    """)

    candidate_rows = con.execute("SELECT count(*) FROM scope").fetchone()[0]
    if plan_id in (2, 3):
        con.execute("""
            CREATE OR REPLACE TEMP VIEW population AS
            SELECT * FROM scope
            WHERE number_of_persons_injured IS NOT NULL
              AND number_of_persons_killed IS NOT NULL
        """)
    else:
        con.execute("CREATE OR REPLACE TEMP VIEW population AS SELECT * FROM scope")
    total_rows = con.execute("SELECT count(*) FROM population").fetchone()[0]
    missing_dates = con.execute(f"SELECT count(*) FROM read_parquet('{data_path}') WHERE crash_date IS NULL").fetchone()[0]
    missing_cross = con.execute("""
        SELECT count(*) FILTER (WHERE cross_street_name IS NULL),
               count(*) FILTER (WHERE cross_street_name IS NOT NULL AND trim(cross_street_name) = ''),
               count(*) FILTER (WHERE cross_street_name IS NOT NULL AND trim(cross_street_name) <> '' AND upper(trim(cross_street_name)) IN (SELECT unnest(?))),
               count(*) FILTER (WHERE cross_street_name IS NOT NULL AND trim(cross_street_name) <> '' AND upper(trim(cross_street_name)) NOT IN (SELECT unnest(?)))
        FROM population
    """, [PLACEHOLDERS, PLACEHOLDERS]).fetchone()

    annual = con.execute("""
        SELECT year(crash_date) AS year, count(*) AS rows,
               count(*) FILTER (WHERE cross_street_name IS NULL OR trim(cross_street_name) = '' OR upper(trim(cross_street_name)) IN (SELECT unnest(?))) AS no_cross_street_recorded,
               count(*) FILTER (WHERE cross_street_name IS NOT NULL AND trim(cross_street_name) <> '' AND upper(trim(cross_street_name)) NOT IN (SELECT unnest(?))) AS cross_street_recorded
        FROM population GROUP BY year ORDER BY year
    """, [PLACEHOLDERS, PLACEHOLDERS]).fetchall()

    facts = [
        ("final_population_rows_2013_through_2025", total_rows),
        ("crash_date_missing_rows_before_year_filter", missing_dates),
        ("rows_excluded_for_missing_crash_date", missing_dates),
        ("cross_street_name_NULL_rows_in_final_population", missing_cross[0]),
        ("cross_street_name_blank_or_whitespace_rows_in_final_population", missing_cross[1]),
        ("cross_street_name_placeholder_rows_in_final_population", missing_cross[2]),
        ("cross_street_name_recorded_nonplaceholder_rows_in_final_population", missing_cross[3]),
        ("cross_street_name_missing_or_placeholder_rows_in_final_population", missing_cross[0] + missing_cross[1] + missing_cross[2]),
    ]
    if plan_id in (2, 3):
        injury_missing = con.execute("SELECT count(*) FROM scope WHERE number_of_persons_injured IS NULL").fetchone()[0]
        killed_missing = con.execute("SELECT count(*) FROM scope WHERE number_of_persons_killed IS NULL").fetchone()[0]
        either_missing = con.execute("""
            SELECT count(*) FROM scope
            WHERE number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL
        """).fetchone()[0]
        facts.extend([
            ("candidate_rows_in_full_years_before_outcome_filter", candidate_rows),
            ("rows_excluded_for_missing_outcome_counts", candidate_rows - total_rows),
            ("number_of_persons_injured_missing_rows_before_outcome_filter", injury_missing),
            ("number_of_persons_killed_missing_rows_before_outcome_filter", killed_missing),
            ("rows_missing_either_persons_injured_or_killed_count", either_missing),
        ])
    for year, count, no_cross, with_cross in annual:
        facts.extend([
            (f"{year}_population_rows", count),
            (f"{year}_cross_street_missing_or_placeholder_share", f"{(no_cross / count):.8f}"),
            (f"{year}_no_cross_street_recorded_rows", no_cross),
            (f"{year}_cross_street_recorded_rows", with_cross),
        ])
    annual_diffs = [(abs(annual[i][1] - annual[i - 1][1]), annual[i - 1][0], annual[i][0], annual[i][1] - annual[i - 1][1]) for i in range(1, len(annual))]
    _, prior_year, current_year, change = max(annual_diffs)
    facts.append(("largest_absolute_neighboring_year_population_change", f"{prior_year}_to_{current_year}:{change:+d}"))
    for year, count, first_date, last_date in coverage:
        is_partial = first_date.month > 1 or first_date.day > 1 or last_date.month < 12 or last_date.day < 31
        facts.extend([
            (f"{year}_file_rows_for_coverage_assessment", count),
            (f"{year}_first_observed_crash_date", str(first_date)),
            (f"{year}_last_observed_crash_date", str(last_date)),
            (f"{year}_observed_calendar_span_is_partial", str(is_partial).lower()),
        ])
    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
    con.execute("DROP VIEW population")
    con.execute("DROP VIEW scope")

print("Final-plan data checks saved for all three framings.")
