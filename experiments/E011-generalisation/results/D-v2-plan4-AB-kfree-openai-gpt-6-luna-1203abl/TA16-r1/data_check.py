import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
DATA = str(ROOT / "data" / "crashes.parquet")
OUT = Path(__file__).resolve().parent
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
SENTINELS = "NULL, empty/whitespace, unspecified, unknown, not stated, not reported, not available, n/a, none"

con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{DATA}')")
facts = []


def add(fact, value):
    facts.append({"fact": fact, "value": str(value)})


overall = con.execute(
    """SELECT COUNT(*) AS rows, COUNT(*) FILTER (WHERE crash_date IS NULL) AS no_date,
              MIN(crash_date) AS first_date, MAX(crash_date) AS last_date
       FROM crashes"""
).fetchone()
add("all_file_rows", overall[0])
add("rows_with_missing_crash_date_no_calendar_year", overall[1])
add("file_first_crash_date", overall[2])
add("file_last_crash_date", overall[3])

years = con.execute(
    """SELECT YEAR(crash_date) AS year, COUNT(*) AS rows,
              MIN(crash_date) AS first_date, MAX(crash_date) AS last_date,
              COUNT(*) FILTER (WHERE crash_date IS NULL) AS missing_date_rows
       FROM crashes GROUP BY year ORDER BY year"""
).fetchall()
for year, rows, first, last, missing_date_rows in years:
    label = "NULL" if year is None else str(year)
    add(f"rows_in_year_{label}", rows)
    add(f"date_coverage_in_year_{label}", f"{first} through {last}")
    add(f"missing_crash_date_rows_in_year_{label}", missing_date_rows)

FULL_START, FULL_END = 2013, 2025
complete_year_rows = [(year, rows) for year, rows, *_ in years if year is not None and FULL_START <= year <= FULL_END]
add(f"rows_in_complete_years_{FULL_START}_{FULL_END}", sum(rows for _, rows in complete_year_rows))
for (year_a, rows_a), (year_b, rows_b) in zip(complete_year_rows, complete_year_rows[1:]):
    add(f"row_count_change_{year_a}_to_{year_b}", rows_b - rows_a)
largest_change = max(
    ((abs(rows_b - rows_a), year_a, year_b, rows_b - rows_a) for (year_a, rows_a), (year_b, rows_b) in zip(complete_year_rows, complete_year_rows[1:])),
    default=(0, None, None, 0),
)
add("largest_absolute_neighboring_year_row_change_in_complete_years", f"{largest_change[1]} to {largest_change[2]}: {largest_change[3]} rows")

for column in FACTORS:
    quoted = '"' + column + '"'
    total = con.execute(
        f"""SELECT COUNT(*) FILTER (WHERE {quoted} IS NULL OR
                     lower(trim(CAST({quoted} AS VARCHAR))) IN
                     ('', 'unspecified', 'unknown', 'not stated', 'not reported', 'not available', 'n/a', 'none')) AS missing_like,
                  COUNT(*) FILTER (WHERE lower(trim(CAST({quoted} AS VARCHAR))) = 'unspecified') AS default_unspecified,
                  COUNT(*) FILTER (WHERE lower(trim(CAST({quoted} AS VARCHAR))) IN
                     ('unknown', 'not stated', 'not reported', 'not available', 'n/a', 'none')) AS other_unknown_labels,
                  COUNT(*) FILTER (WHERE {quoted} IS NULL) AS nulls,
                  COUNT(*) FILTER (WHERE {quoted} IS NOT NULL AND trim(CAST({quoted} AS VARCHAR)) = '') AS blanks
           FROM crashes"""
    ).fetchone()
    add(f"{column}_missing_like_all_years", total[0])
    add(f"{column}_default_unspecified_all_years", total[1])
    add(f"{column}_other_unknown_labels_all_years", total[2])
    add(f"{column}_nulls_all_years", total[3])
    add(f"{column}_blank_strings_all_years", total[4])
    full_year_total = con.execute(
        f"""SELECT COUNT(*) FILTER (WHERE {quoted} IS NULL OR
                     lower(trim(CAST({quoted} AS VARCHAR))) IN
                     ('', 'unspecified', 'unknown', 'not stated', 'not reported', 'not available', 'n/a', 'none')) AS missing_like,
                  COUNT(*) FILTER (WHERE lower(trim(CAST({quoted} AS VARCHAR))) = 'unspecified') AS default_unspecified,
                  COUNT(*) FILTER (WHERE lower(trim(CAST({quoted} AS VARCHAR))) IN
                     ('unknown', 'not stated', 'not reported', 'not available', 'n/a', 'none')) AS other_unknown_labels,
                  COUNT(*) FILTER (WHERE {quoted} IS NULL) AS nulls,
                  COUNT(*) FILTER (WHERE {quoted} IS NOT NULL AND trim(CAST({quoted} AS VARCHAR)) = '') AS blanks
           FROM crashes WHERE YEAR(crash_date) BETWEEN {FULL_START} AND {FULL_END}"""
    ).fetchone()
    add(f"{column}_missing_like_complete_years_{FULL_START}_{FULL_END}", full_year_total[0])
    add(f"{column}_default_unspecified_complete_years_{FULL_START}_{FULL_END}", full_year_total[1])
    add(f"{column}_other_unknown_labels_complete_years_{FULL_START}_{FULL_END}", full_year_total[2])
    add(f"{column}_nulls_complete_years_{FULL_START}_{FULL_END}", full_year_total[3])
    add(f"{column}_blank_strings_complete_years_{FULL_START}_{FULL_END}", full_year_total[4])
    yearly = con.execute(
        f"""SELECT YEAR(crash_date) AS year,
                  COUNT(*) FILTER (WHERE {quoted} IS NULL OR
                       lower(trim(CAST({quoted} AS VARCHAR))) IN
                       ('', 'unspecified', 'unknown', 'not stated', 'not reported', 'not available', 'n/a', 'none')) AS missing_like,
                  COUNT(*) FILTER (WHERE lower(trim(CAST({quoted} AS VARCHAR))) = 'unspecified') AS default_unspecified
           FROM crashes GROUP BY year ORDER BY year"""
    ).fetchall()
    for year, missing_like, default_unspecified in yearly:
        label = "NULL" if year is None else str(year)
        add(f"{column}_missing_like_in_year_{label}", missing_like)
        add(f"{column}_default_unspecified_in_year_{label}", default_unspecified)

for plan_id in (1, 2):
    path = OUT / f"check_{plan_id}.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(facts)

print(f"Wrote {len(facts)} checked facts to check_1.csv and check_2.csv")
