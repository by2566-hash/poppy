import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
FACTOR_COLUMNS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
MISSING_LABELS = (
    "", "unspecified", "unknown", "not stated", "not applicable", "n/a", "na", "none"
)
FINAL_YEARS = range(2013, 2026)


def qident(name):
    return '"' + name.replace('"', '""') + '"'


def missing_expr(column):
    col = qident(column)
    labels = ", ".join("'" + value.replace("'", "''") + "'" for value in MISSING_LABELS)
    text = f"lower(trim(CAST({col} AS VARCHAR)))"
    return f"({col} IS NULL OR {text} IN ({labels}) OR regexp_matches({text}, '^[0-9]+$'))"


con = duckdb.connect()
con.execute("CREATE VIEW crashes AS SELECT crash_date, " + ", ".join(qident(c) for c in FACTOR_COLUMNS) + f" FROM read_parquet('{DATA.as_posix()}')")
date_info = con.execute("SELECT min(crash_date), max(crash_date), count(*) FILTER (WHERE crash_date IS NULL) FROM crashes").fetchone()
min_date, max_date, missing_date_rows = date_info
year_counts = con.execute("SELECT year(crash_date) AS yr, count(*) AS n FROM crashes WHERE crash_date IS NOT NULL GROUP BY yr ORDER BY yr").fetchall()

facts = []
facts.append(("rows_with_missing_crash_date_excluded_from_year_groups", int(missing_date_rows)))
facts.append(("earliest_usable_crash_date", str(min_date)))
facts.append(("latest_usable_crash_date", str(max_date)))
facts.append(("usable_crash_date_years", ",".join(str(y) for y, _ in year_counts)))
for year, count in year_counts:
    facts.append((f"population_rows_year_{year}", int(count)))
facts.append(("final_complete_calendar_years", f"{min(FINAL_YEARS)}-{max(FINAL_YEARS)}"))
year_filter = f"year(crash_date) BETWEEN {min(FINAL_YEARS)} AND {max(FINAL_YEARS)}"
final_population_n = con.execute(f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND {year_filter}").fetchone()[0]
facts.append(("final_population_rows_2013_2025", int(final_population_n)))

partial = []
if min_date is not None and (min_date.month, min_date.day) != (1, 1):
    partial.append(f"{min_date.year}: observed dates start {min_date}; first day of year not present at file boundary")
if max_date is not None and (max_date.month, max_date.day) != (12, 31):
    partial.append(f"{max_date.year}: observed dates end {max_date}; last day of year not present at file boundary")
facts.append(("partial_boundary_years_by_observed_date_range", "; ".join(partial) if partial else "none at observed date boundaries"))

for column in FACTOR_COLUMNS:
    col = qident(column)
    miss = missing_expr(column)
    unspecified = f"(lower(trim(CAST({col} AS VARCHAR))) = 'unspecified')"
    row = con.execute(
        f"SELECT count(*) FILTER (WHERE {miss}), count(*) FILTER (WHERE {unspecified}) "
        f"FROM crashes WHERE crash_date IS NOT NULL AND {year_filter}"
    ).fetchone()
    facts.append((f"{column}_missing_or_unknown_rows_in_population", int(row[0])))
    facts.append((f"{column}_default_unspecified_rows_in_population", int(row[1])))
    numeric = con.execute(
        f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND {year_filter} "
        f"AND regexp_matches(lower(trim(CAST({col} AS VARCHAR))), '^[0-9]+$')"
    ).fetchone()[0]
    facts.append((f"{column}_impossible_numeric_label_rows_in_population", int(numeric)))
    labels = con.execute(
        f"SELECT DISTINCT trim(CAST({col} AS VARCHAR)) FROM crashes "
        f"WHERE crash_date IS NOT NULL AND {year_filter} AND {col} IS NOT NULL "
        f"AND lower(trim(CAST({col} AS VARCHAR))) NOT IN ({', '.join(repr(x) for x in MISSING_LABELS)}) "
        f"AND NOT regexp_matches(lower(trim(CAST({col} AS VARCHAR))), '^[0-9]+$') "
        f"ORDER BY 1"
    ).fetchall()
    facts.append((f"{column}_distinct_nonmissing_labels", " | ".join(str(r[0]) for r in labels)))

# Summarize factor-field completeness without grouping rows by the outcome label.
factor_missing = " OR ".join(missing_expr(c) for c in FACTOR_COLUMNS)
completeness = con.execute(
    f"SELECT count(*) FILTER (WHERE ({factor_missing})), "
    f"count(*) FILTER (WHERE NOT ({factor_missing})) "
    f"FROM crashes WHERE crash_date IS NOT NULL AND {year_filter}"
).fetchone()
facts.extend([
    ("rows_with_at_least_one_missing_unknown_or_impossible_factor", int(completeness[0])),
    ("rows_with_all_five_factor_fields_nonmissing", int(completeness[1])),
])

for framing_id in (1, 2):
    path = OUT / f"check_{framing_id}.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
    print(f"Wrote {path}")
    print(f"Rows with usable dates: {sum(n for _, n in year_counts)}; final complete-year population rows: {final_population_n}")
    print(f"Boundary-year date range: {min_date} through {max_date}; partial: {partial}")
    print(f"Rows with any missing/unknown/impossible factor field / all five populated: {completeness}")
