import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
PARQUET = ROOT / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent

con = duckdb.connect()
con.execute("SET TimeZone='UTC'")
summary = con.execute(
    """
    SELECT count(*) AS all_rows,
           count(*) FILTER (WHERE crash_date IS NULL) AS missing_date_rows,
           min(crash_date) AS first_date,
           max(crash_date) AS last_date
    FROM read_parquet(?)
    """,
    [str(PARQUET)],
).fetchone()

all_rows, missing_dates, first_date, last_date = summary
facts = [
    ("dated_population_rows", all_rows - missing_dates),
    ("rows_missing_crash_date_year_unassignable", missing_dates),
    ("first_valid_crash_date", str(first_date)),
    ("last_valid_crash_date", str(last_date)),
]

year_rows = con.execute(
    """
    SELECT year(crash_date) AS year,
           count(*) AS dated_rows,
           count(*) FILTER (WHERE lower(trim(borough)) = 'manhattan') AS manhattan_rows,
           count(*) FILTER (WHERE borough IS NULL) AS borough_null,
           count(*) FILTER (WHERE borough IS NOT NULL AND trim(borough) = '') AS borough_blank,
           count(*) FILTER (
             WHERE borough IS NOT NULL
               AND lower(trim(borough)) IN ('unknown', 'unspecified', 'n/a', 'na', 'null', 'none', 'not provided')
           ) AS borough_unknown_word,
           count(*) FILTER (
             WHERE borough IS NOT NULL
               AND trim(borough) <> ''
               AND lower(trim(borough)) NOT IN (
                 'manhattan', 'bronx', 'brooklyn', 'queens', 'staten island',
                 'unknown', 'unspecified', 'n/a', 'na', 'null', 'none', 'not provided'
               )
           ) AS borough_unrecognized,
           min(crash_date) AS first_date,
           max(crash_date) AS last_date
    FROM read_parquet(?)
    WHERE crash_date IS NOT NULL
    GROUP BY year(crash_date)
    ORDER BY year
    """,
    [str(PARQUET)],
).fetchall()

for row in year_rows:
    year, dated, manhattan, nulls, blanks, unknown, unrecognized, first, last = row
    facts.extend([
        (f"{year}_dated_rows_in_plan_year", dated),
        (f"{year}_manhattan_rows_in_plan_population", manhattan),
        (f"{year}_borough_null_rows_before_filter", nulls),
        (f"{year}_borough_blank_rows_before_filter", blanks),
        (f"{year}_borough_unknown_word_rows_before_filter", unknown),
        (f"{year}_borough_unrecognized_rows_before_filter", unrecognized),
        (f"{year}_first_valid_crash_date", str(first)),
        (f"{year}_last_valid_crash_date", str(last)),
        (f"{year}_date_span_partial_year", first.month != 1 or first.day != 1 or last.month != 12 or last.day != 31),
    ])

complete_year_rows = [row for row in year_rows if 2013 <= row[0] <= 2025]
facts.extend([
    ("final_plan_years", "2013-2025 inclusive"),
    ("excluded_2012_partial_year_dated_rows", next(row[1] for row in year_rows if row[0] == 2012)),
    ("excluded_2026_partial_year_dated_rows", next(row[1] for row in year_rows if row[0] == 2026)),
    ("final_plan_dated_rows_2013_2025", sum(row[1] for row in complete_year_rows)),
    ("final_plan_manhattan_rows_2013_2025", sum(row[2] for row in complete_year_rows)),
    ("final_plan_null_borough_rows_2013_2025", sum(row[3] for row in complete_year_rows)),
    ("final_plan_blank_borough_rows_2013_2025", sum(row[4] for row in complete_year_rows)),
    ("final_plan_unknown_word_borough_rows_2013_2025", sum(row[5] for row in complete_year_rows)),
    ("final_plan_unrecognized_borough_rows_2013_2025", sum(row[6] for row in complete_year_rows)),
])

for column_index, label in ((1, "all_dated_rows"), (2, "manhattan_rows")):
    adjacent_changes = [
        (abs(complete_year_rows[i][column_index] - complete_year_rows[i - 1][column_index]),
         complete_year_rows[i - 1][0], complete_year_rows[i][0],
         complete_year_rows[i][column_index] - complete_year_rows[i - 1][column_index])
        for i in range(1, len(complete_year_rows))
    ]
    largest = max(adjacent_changes)
    facts.append((f"largest_neighboring_year_change_{label}_2013_2025", {
        "from_year": largest[1],
        "to_year": largest[2],
        "change_rows": largest[3],
        "absolute_change_rows": largest[0],
    }))

for plan_id in (1, 2):
    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        for fact, value in facts:
            writer.writerow([fact, json.dumps(value, ensure_ascii=False)])
