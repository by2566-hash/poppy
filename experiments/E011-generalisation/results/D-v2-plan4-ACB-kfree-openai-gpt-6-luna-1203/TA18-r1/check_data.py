import csv
from pathlib import Path

import duckdb


OUT = Path("out")
con = duckdb.connect()
con.execute("""
    CREATE VIEW crashes AS
    SELECT crash_date, borough, number_of_persons_killed
    FROM read_parquet('data/crashes.parquet')
""")

date_bounds = con.execute("""
    SELECT MIN(crash_date), MAX(crash_date)
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01'
""").fetchone()
rows_by_year = con.execute("""
    SELECT
        YEAR(crash_date) AS year,
        COUNT(*) AS nyc_crash_rows,
        COUNT(*) FILTER (
            WHERE borough IS NULL
               OR TRIM(borough) = ''
               OR UPPER(TRIM(borough)) IN ('UNKNOWN', 'UNSPECIFIED', 'N/A', 'NA', 'NULL', 'NOT REPORTED')
        ) AS borough_missing_or_unknown,
        COUNT(*) FILTER (
            WHERE UPPER(TRIM(borough)) = 'MANHATTAN'
        ) AS manhattan_rows_before_outcome_filter,
        COUNT(*) FILTER (
            WHERE UPPER(TRIM(borough)) = 'MANHATTAN'
              AND number_of_persons_killed IS NULL
        ) AS manhattan_rows_missing_killed,
        COUNT(*) FILTER (
            WHERE UPPER(TRIM(borough)) = 'MANHATTAN'
              AND number_of_persons_killed IS NOT NULL
        ) AS eligible_manhattan_rows
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01'
    GROUP BY YEAR(crash_date)
    ORDER BY year
""").fetchall()
class_rows_by_year = con.execute("""
    SELECT
        YEAR(crash_date) AS year,
        COUNT(*) FILTER (
            WHERE UPPER(TRIM(borough)) = 'MANHATTAN'
              AND number_of_persons_killed = 0
        ) AS manhattan_rows_zero_killed,
        COUNT(*) FILTER (
            WHERE UPPER(TRIM(borough)) = 'MANHATTAN'
              AND number_of_persons_killed < 0
        ) AS manhattan_rows_impossible_negative_killed,
        COUNT(*) FILTER (
            WHERE UPPER(TRIM(borough)) = 'MANHATTAN'
              AND number_of_persons_killed IS NOT NULL
              AND number_of_persons_killed >= 0
        ) AS eligible_manhattan_rows_nonnegative_killed
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01'
    GROUP BY YEAR(crash_date)
    ORDER BY year
""").fetchall()

facts = [
    ("years_in_scope", "2013 onward, pending selection of last fully covered calendar year"),
    ("date_bounds_for_scope", f"{date_bounds[0]} through {date_bounds[1]}"),
]
for year, nyc, borough_missing, manhattan, killed_missing, eligible in rows_by_year:
    facts.extend([
        (f"nyc_crash_rows_{year}", nyc),
        (f"borough_missing_or_unknown_rows_{year}_before_borough_filter", borough_missing),
        (f"manhattan_crash_rows_{year}_before_killed_missing_filter", manhattan),
        (f"manhattan_rows_{year}_missing_number_of_persons_killed", killed_missing),
        (f"eligible_manhattan_crash_rows_{year}", eligible),
    ])

complete_year_rows = [row for row in rows_by_year if 2013 <= row[0] <= 2025]
nyc_total = sum(row[1] for row in complete_year_rows)
borough_missing_total = sum(row[2] for row in complete_year_rows)
manhattan_total = sum(row[3] for row in complete_year_rows)
killed_missing_total = sum(row[4] for row in complete_year_rows)
eligible_total = sum(row[5] for row in complete_year_rows)
facts.extend([
    ("complete_years_used", "2013-2025"),
    ("nyc_crash_rows_2013_2025", nyc_total),
    ("borough_missing_or_unknown_rows_2013_2025_before_borough_filter", borough_missing_total),
    ("borough_missing_or_unknown_share_of_nyc_rows_2013_2025_before_borough_filter", borough_missing_total / nyc_total),
    ("manhattan_crash_rows_2013_2025_before_killed_missing_filter", manhattan_total),
    ("manhattan_rows_2013_2025_missing_number_of_persons_killed", killed_missing_total),
    ("manhattan_missing_killed_share_2013_2025", killed_missing_total / manhattan_total),
    ("eligible_manhattan_crash_rows_2013_2025", eligible_total),
])

if rows_by_year:
    last_year = rows_by_year[-1][0]
    last_max = con.execute("""
        SELECT MAX(crash_date) FROM crashes WHERE YEAR(crash_date) = ?
    """, [last_year]).fetchone()[0]
    facts.append(("last_observed_year", last_year))
    facts.append(("last_observed_date_in_last_year", str(last_max)))
    facts.append(("last_year_is_partial_by_date_bound", str(last_max.month < 12 or last_max.day < 31).lower()))
    first_year = rows_by_year[0][0]
    first_min = con.execute("""
        SELECT MIN(crash_date) FROM crashes WHERE YEAR(crash_date) = ?
    """, [first_year]).fetchone()[0]
    facts.append(("first_observed_year", first_year))
    facts.append(("first_observed_date_in_first_year", str(first_min)))
    facts.append(("first_year_is_partial_by_date_bound", str(first_min.month > 1 or first_min.day > 1).lower()))

for option_id in (1, 2):
    option_facts = list(facts)
    if option_id == 2:
        for year, zero_count, negative_count, usable_count in class_rows_by_year:
            option_facts.extend([
                (f"manhattan_rows_{year}_with_zero_killed", zero_count),
                (f"manhattan_rows_{year}_with_impossible_negative_killed", negative_count),
                (f"eligible_manhattan_crash_rows_{year}_nonnegative_killed", usable_count),
            ])
        complete_classes = [row for row in class_rows_by_year if 2013 <= row[0] <= 2025]
        option_facts.extend([
            ("manhattan_rows_2013_2025_with_zero_killed", sum(row[1] for row in complete_classes)),
            ("manhattan_rows_2013_2025_with_impossible_negative_killed", sum(row[2] for row in complete_classes)),
            ("eligible_manhattan_crash_rows_2013_2025_nonnegative_killed", sum(row[3] for row in complete_classes)),
        ])
    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(option_facts)
