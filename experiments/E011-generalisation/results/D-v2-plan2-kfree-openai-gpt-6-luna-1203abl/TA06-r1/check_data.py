import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"

con = duckdb.connect()
data_path_sql = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, borough, number_of_motorist_injured, number_of_motorist_killed FROM read_parquet('{data_path_sql}')")
FIRST_YEAR = 2013
LAST_YEAR = 2025

# This is a row/field coverage check only. It deliberately does not inspect
# outcome magnitudes or calculate any outcome total, share, or rate.
year_rows = con.execute(
    f"""
    SELECT
      EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
      COUNT(*) AS rows_all,
      COUNT(*) FILTER (WHERE UPPER(TRIM(borough)) = 'BRONX') AS rows_bronx,
      COUNT(*) FILTER (WHERE UPPER(TRIM(borough)) = 'MANHATTAN') AS rows_manhattan,
      MIN(crash_date) AS first_date,
      MAX(crash_date) AS last_date
    FROM crashes
    WHERE crash_date IS NOT NULL
      AND EXTRACT(YEAR FROM crash_date) BETWEEN {FIRST_YEAR} AND {LAST_YEAR}
    GROUP BY 1
    ORDER BY 1
    """
).fetchall()

missing_date = con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
borough_quality = con.execute(
    f"""
    SELECT
      COUNT(*) FILTER (WHERE borough IS NULL OR TRIM(borough) = '') AS missing,
      COUNT(*) FILTER (WHERE UPPER(TRIM(borough)) IN ('UNKNOWN', 'UNSPECIFIED', 'N/A', 'NA', 'NONE', 'NULL', 'NOT PROVIDED', 'NOT REPORTED')) AS unknown_default,
      COUNT(*) FILTER (WHERE borough IS NOT NULL AND TRIM(borough) <> '' AND UPPER(TRIM(borough)) NOT IN ('BRONX', 'BROOKLYN', 'MANHATTAN', 'QUEENS', 'STATEN ISLAND', 'UNKNOWN', 'UNSPECIFIED', 'N/A', 'NA', 'NONE', 'NULL', 'NOT PROVIDED', 'NOT REPORTED')) AS other_label
    FROM crashes
    WHERE crash_date IS NOT NULL
      AND EXTRACT(YEAR FROM crash_date) BETWEEN {FIRST_YEAR} AND {LAST_YEAR}
    """
).fetchone()

checks = []

def add(fact, value):
    checks.append({"fact": str(fact), "value": str(value)})

add(f"final_years_{FIRST_YEAR}_through_{LAST_YEAR}", f"complete calendar years only")
add("all_rows_missing_crash_date_outside_year_scope", missing_date)
add("final_years_all_crash_rows", sum(row[1] for row in year_rows))
add("crashes_missing_crash_date_rows_outside_year_scope", missing_date)
final_rows = sum(row[1] for row in year_rows)
add("borough_missing_null_or_blank_rows", borough_quality[0])
add("borough_unknown_or_default_label_rows", borough_quality[1])
add("borough_unrecognized_label_rows", borough_quality[2])
add("borough_missing_share_of_final_year_rows_percent", f"{borough_quality[0] / final_rows * 100:.3f}" if final_rows else "n/a")
add("final_years_Bronx_rows", sum(row[2] for row in year_rows))
add("final_years_Manhattan_rows", sum(row[3] for row in year_rows))
add("final_years_other_known_borough_rows_not_in_comparison", con.execute(
    f"SELECT COUNT(*) FROM crashes WHERE crash_date IS NOT NULL AND EXTRACT(YEAR FROM crash_date) BETWEEN {FIRST_YEAR} AND {LAST_YEAR} AND UPPER(TRIM(borough)) IN ('BROOKLYN', 'QUEENS', 'STATEN ISLAND')"
).fetchone()[0])

# Keep the partial boundary years visible in the check file to document the
# rows excluded when the initial all-years plan was narrowed to full years.
for year in (2012, 2026):
    partial = con.execute(
        """
        SELECT COUNT(*),
               COUNT(*) FILTER (WHERE UPPER(TRIM(borough)) = 'BRONX'),
               COUNT(*) FILTER (WHERE UPPER(TRIM(borough)) = 'MANHATTAN'),
               MIN(crash_date), MAX(crash_date)
        FROM crashes WHERE EXTRACT(YEAR FROM crash_date) = ?
        """,
        [year],
    ).fetchone()
    add(f"excluded_partial_year_{year}_all_rows", partial[0])
    add(f"excluded_partial_year_{year}_Bronx_rows", partial[1])
    add(f"excluded_partial_year_{year}_Manhattan_rows", partial[2])
    add(f"excluded_partial_year_{year}_date_coverage", f"{partial[3]} through {partial[4]}")

for year, rows_all, rows_bronx, rows_manhattan, first_date, last_date in year_rows:
    add(f"year_{year}_all_crash_rows", rows_all)
    add(f"year_{year}_Bronx_rows_normalized_case_whitespace", rows_bronx)
    add(f"year_{year}_Manhattan_rows_normalized_case_whitespace", rows_manhattan)
    add(f"year_{year}_date_coverage_first_to_last", f"{first_date} through {last_date}")
    add(f"year_{year}_is_partial_calendar_year", not (str(first_date) <= f"{year}-01-01" and str(last_date) >= f"{year}-12-31"))
    missing_borough_year = con.execute(
        "SELECT COUNT(*) FROM crashes WHERE EXTRACT(YEAR FROM crash_date) = ? AND (borough IS NULL OR TRIM(borough) = '')",
        [year],
    ).fetchone()[0]
    add(f"year_{year}_borough_missing_null_or_blank_rows", missing_borough_year)
    borough_labels_year = con.execute(
        """
        SELECT
          COUNT(*) FILTER (WHERE UPPER(TRIM(borough)) IN ('UNKNOWN', 'UNSPECIFIED', 'N/A', 'NA', 'NONE', 'NULL', 'NOT PROVIDED', 'NOT REPORTED')),
          COUNT(*) FILTER (WHERE borough IS NOT NULL AND TRIM(borough) <> '' AND UPPER(TRIM(borough)) NOT IN ('BRONX', 'BROOKLYN', 'MANHATTAN', 'QUEENS', 'STATEN ISLAND', 'UNKNOWN', 'UNSPECIFIED', 'N/A', 'NA', 'NONE', 'NULL', 'NOT PROVIDED', 'NOT REPORTED'))
        FROM crashes WHERE EXTRACT(YEAR FROM crash_date) = ?
        """,
        [year],
    ).fetchone()
    add(f"year_{year}_borough_unknown_or_default_label_rows", borough_labels_year[0])
    add(f"year_{year}_borough_unrecognized_label_rows", borough_labels_year[1])

for label, borough_test in [("Bronx", "UPPER(TRIM(borough)) = 'BRONX'"), ("Manhattan", "UPPER(TRIM(borough)) = 'MANHATTAN'")]:
    # Counts only missingness for summed outcomes, never their values.
    for field in ("number_of_motorist_injured", "number_of_motorist_killed"):
        value = con.execute(
            f"SELECT COUNT(*) FROM crashes WHERE crash_date IS NOT NULL AND EXTRACT(YEAR FROM crash_date) BETWEEN {FIRST_YEAR} AND {LAST_YEAR} AND {borough_test} AND {field} IS NULL"
        ).fetchone()[0]
        add(f"{label}_{field}_missing_rows_final_years", value)
        for year, *_ in year_rows:
            value_year = con.execute(
                f"SELECT COUNT(*) FROM crashes WHERE EXTRACT(YEAR FROM crash_date) = ? AND {borough_test} AND {field} IS NULL",
                [year],
            ).fetchone()[0]
            add(f"year_{year}_{label}_{field}_missing_rows", value_year)

for plan_id in (1, 2, 3, 4):
    with (OUT / f"check_{plan_id}.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(checks)

print(json.dumps(checks, indent=2))
