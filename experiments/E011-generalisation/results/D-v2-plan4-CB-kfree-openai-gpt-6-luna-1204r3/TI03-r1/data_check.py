import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
YEARS = range(2013, 2026)
UNKNOWN_TOKENS = ("unknown", "unspecified", "not stated", "not reported", "n/a", "na", "none", "null")


def save_facts(path, facts):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)


con = duckdb.connect()
con.from_parquet(str(DATA)).create_view("crashes")
date_rows = con.execute(
    """SELECT CAST(crash_date AS VARCHAR), year(crash_date)
       FROM crashes
       WHERE crash_date >= DATE '2013-01-01' AND crash_date <= DATE '2025-12-31'"""
).fetchall()
facts_common = [("rows_in_year_range_2013_2025", len(date_rows))]
for year in YEARS:
    n = sum(row_year == year for _, row_year in date_rows)
    dates = [date for date, row_year in date_rows if row_year == year]
    facts_common.append((f"rows_in_year_{year}", n))
    if dates:
        first, last = min(dates), max(dates)
        full = first <= f"{year}-01-01" and last >= f"{year}-12-31"
        facts_common.append((f"year_{year}_date_coverage", f"{first} through {last}; full calendar year={str(full).lower()}"))
    else:
        facts_common.append((f"year_{year}_date_coverage", "no dated rows"))
missing_dates = con.execute(
    """SELECT count(*) FROM crashes
       WHERE crash_date IS NULL"""
).fetchone()[0]
facts_common.append(("crash_date_missing_in_file_rows_excluded_from_year_grouping", missing_dates))
save_facts(OUT / "check_1.csv", facts_common)

factor_cols = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
facts_proxy = list(facts_common)
year_filter = "crash_date >= DATE '2013-01-01' AND crash_date <= DATE '2025-12-31'"
for col in factor_cols:
    quoted = '"' + col + '"'
    unknown_sql = ", ".join("'" + token.replace("'", "''") + "'" for token in UNKNOWN_TOKENS)
    missing_count = con.execute(
        f"""SELECT count(*) FROM crashes WHERE {year_filter} AND
            ({quoted} IS NULL OR trim(CAST({quoted} AS VARCHAR)) = '' OR
             lower(trim(CAST({quoted} AS VARCHAR))) IN ({unknown_sql}))"""
    ).fetchone()[0]
    null_count = con.execute(
        f"SELECT count(*) FROM crashes WHERE {year_filter} AND {quoted} IS NULL"
    ).fetchone()[0]
    blank_count = con.execute(
        f"""SELECT count(*) FROM crashes WHERE {year_filter} AND {quoted} IS NOT NULL
            AND trim(CAST({quoted} AS VARCHAR)) = ''"""
    ).fetchone()[0]
    sentinel_count = con.execute(
        f"""SELECT count(*) FROM crashes WHERE {year_filter} AND {quoted} IS NOT NULL
            AND lower(trim(CAST({quoted} AS VARCHAR))) IN ({unknown_sql})"""
    ).fetchone()[0]
    unspecified_count = con.execute(
        f"""SELECT count(*) FROM crashes WHERE {year_filter} AND {quoted} IS NOT NULL
            AND lower(trim(CAST({quoted} AS VARCHAR))) = 'unspecified'"""
    ).fetchone()[0]
    facts_proxy.extend([
        (f"{col}_missing_in_any_form_rows_in_2013_2025", missing_count),
        (f"{col}_null_rows_in_2013_2025", null_count),
        (f"{col}_blank_rows_in_2013_2025", blank_count),
        (f"{col}_unknown_or_unspecified_sentinel_rows_in_2013_2025", sentinel_count),
        (f"{col}_unspecified_default_rows_in_2013_2025", unspecified_count),
    ])
save_facts(OUT / "check_2.csv", facts_proxy)
