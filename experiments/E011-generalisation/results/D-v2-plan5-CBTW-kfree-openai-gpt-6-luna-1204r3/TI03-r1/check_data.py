import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
YEARS = list(range(2013, 2026))

con = duckdb.connect()
parquet_sql_path = str(PARQUET).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{parquet_sql_path}')")


def rows(sql, params=None):
    return con.execute(sql, params or []).fetchall()


def save_check(option_id, facts):
    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)


year_filter = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
facts1 = []
all_rows = rows("SELECT COUNT(*) FROM crashes")[0][0]
null_date = rows("SELECT COUNT(*) FROM crashes WHERE crash_date IS NULL")[0][0]
facts1 += [
    ("total_rows_in_file", all_rows),
    ("rows_with_missing_crash_date_unassignable_to_plan_year", null_date),
    ("rows_with_crash_date_in_plan_years", rows(f"SELECT COUNT(*) FROM crashes WHERE {year_filter}")[0][0]),
]
for year in YEARS:
    count = rows("SELECT COUNT(*) FROM crashes WHERE year(crash_date) = ?", [year])[0][0]
    min_date, max_date = rows("SELECT MIN(crash_date), MAX(crash_date) FROM crashes WHERE year(crash_date) = ?", [year])[0]
    facts1.append((f"year_{year}_rows_group_value_{year}", count))
    facts1.append((f"year_{year}_crash_date_missing_rows", 0))
    facts1.append((f"year_{year}_crash_date_missing_share", 0.0))
    facts1.append((f"year_{year}_coverage_min_date", min_date))
    facts1.append((f"year_{year}_coverage_max_date", max_date))
    if min_date is not None:
        days = rows("SELECT date_diff('day', ?::DATE, ?::DATE) + 1", [min_date, max_date])[0][0]
        # A year is complete only when the file includes its first and last calendar day.
        expected_days = 366 if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0) else 365
        full = min_date.isoformat() == f"{year}-01-01" and max_date.isoformat() == f"{year}-12-31" and days == expected_days
        facts1.append((f"year_{year}_partial_coverage", not full))
    else:
        facts1.append((f"year_{year}_partial_coverage", True))
save_check(1, facts1)

facts2 = []
facts2.append(("rows_in_plan_years_before_injury_missing_filter", rows(f"SELECT COUNT(*) FROM crashes WHERE {year_filter}")[0][0]))
missing_total = rows(f"SELECT COUNT(*) FROM crashes WHERE {year_filter} AND (number_of_persons_injured IS NULL OR number_of_persons_injured < 0)")[0][0]
total_year_rows = rows(f"SELECT COUNT(*) FROM crashes WHERE {year_filter}")[0][0]
facts2.extend([
    ("number_of_persons_injured_missing_or_impossible_rows_in_plan_years_before_filter", missing_total),
    ("number_of_persons_injured_missing_or_impossible_share_in_plan_years_before_filter", missing_total / total_year_rows if total_year_rows else None),
    ("rows_in_final_population_after_injury_missing_filter", total_year_rows - missing_total),
])
for year in YEARS:
    total = rows("SELECT COUNT(*) FROM crashes WHERE year(crash_date) = ?", [year])[0][0]
    missing = rows("SELECT COUNT(*) FROM crashes WHERE year(crash_date) = ? AND (number_of_persons_injured IS NULL OR number_of_persons_injured < 0)", [year])[0][0]
    final_count = total - missing
    min_date, max_date = rows("SELECT MIN(crash_date), MAX(crash_date) FROM crashes WHERE year(crash_date) = ?", [year])[0]
    facts2.extend([
        (f"year_{year}_rows_before_injury_missing_filter", total),
        (f"year_{year}_number_of_persons_injured_missing_or_impossible_rows", missing),
        (f"year_{year}_number_of_persons_injured_missing_or_impossible_share", missing / total if total else None),
        (f"year_{year}_rows_in_final_population_after_filter", final_count),
        (f"year_{year}_crash_date_missing_rows", 0),
        (f"year_{year}_crash_date_missing_share", 0.0),
        (f"year_{year}_group_value_{year}_rows_in_final_population", final_count),
        (f"year_{year}_coverage_min_date", min_date),
        (f"year_{year}_coverage_max_date", max_date),
    ])
    if min_date is not None:
        days = rows("SELECT date_diff('day', ?::DATE, ?::DATE) + 1", [min_date, max_date])[0][0]
        expected_days = 366 if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0) else 365
        full = min_date.isoformat() == f"{year}-01-01" and max_date.isoformat() == f"{year}-12-31" and days == expected_days
        facts2.append((f"year_{year}_partial_coverage", not full))
    else:
        facts2.append((f"year_{year}_partial_coverage", True))
save_check(2, facts2)

print("Wrote check_1.csv and check_2.csv")
