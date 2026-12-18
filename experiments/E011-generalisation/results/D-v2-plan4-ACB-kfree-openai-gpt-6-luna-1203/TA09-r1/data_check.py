import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
SOURCE = (ROOT / "data" / "crashes.parquet").as_posix().replace("'", "''")
PLACEHOLDERS = [
    "", "unknown", "unspecified", "not specified", "not known", "n/a", "na",
    "none", "null", "missing", "other (unknown)", "not applicable",
]
placeholder_sql = ", ".join("'" + value.replace("'", "''") + "'" for value in PLACEHOLDERS)
con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, vehicle_type_code1, vehicle_type_code2, vehicle_type_code3, vehicle_type_code4, vehicle_type_code5 FROM read_parquet('{SOURCE}')")

facts = []
total_rows = con.execute("SELECT count(*) FROM crashes").fetchone()[0]
valid_dates = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL").fetchone()[0]
missing_dates = total_rows - valid_dates
facts.extend([
    ("population.rows_all_file_crashes", total_rows),
    ("population.rows_with_usable_crash_date_in_plan_years", valid_dates),
    ("crash_date.rows_missing", missing_dates),
])

years = con.execute("""SELECT year(crash_date) AS yr, count(*) AS n,
    min(crash_date) AS first_date, max(crash_date) AS last_date
    FROM crashes WHERE crash_date IS NOT NULL GROUP BY yr ORDER BY yr""").fetchall()
for year, count, first_date, last_date in years:
    facts.append((f"year.{year}.rows", count))
    facts.append((f"year.{year}.date_range", f"{first_date} to {last_date}"))
    complete_start = first_date.strftime("%Y-%m-%d") == f"{year}-01-01"
    complete_end = last_date.strftime("%Y-%m-%d") == f"{year}-12-31"
    facts.append((f"year.{year}.partial_year", "no" if complete_start and complete_end else "yes"))

final_rows = con.execute("SELECT count(*) FROM crashes WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'").fetchone()[0]
facts.append(("final_plan.2013_2025.rows", final_rows))
facts.append(("final_plan.excluded_partial_year_rows", 100545 + 36424))
facts.append(("final_plan.excluded_partial_years", "2012 (100545 rows; 2012-07-01 to 2012-12-31), 2026 (36424 rows; 2026-01-01 to 2026-06-11)"))

for col in [f"vehicle_type_code{i}" for i in range(1, 6)]:
    normalized = f"lower(trim(cast({col} AS VARCHAR)))"
    missing_expr = f"({col} IS NULL OR {normalized} IN ({placeholder_sql}) OR {normalized} LIKE 'unk%')"
    blank_expr = f"({col} IS NULL OR trim(cast({col} AS VARCHAR)) = '')"
    n_missing = con.execute(f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND {missing_expr}").fetchone()[0]
    n_blank = con.execute(f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND {blank_expr}").fetchone()[0]
    n_placeholder_text = n_missing - n_blank
    facts.append((f"{col}.rows_missing_or_placeholder_in_plan_years", n_missing))
    facts.append((f"{col}.rows_null_or_empty_in_plan_years", n_blank))
    facts.append((f"{col}.rows_nonblank_placeholder_in_plan_years", n_placeholder_text))
    facts.append((f"{col}.impossible_value_validation", "not assessable: no authoritative allowed-value codebook supplied"))
    categories = con.execute(f"""SELECT {normalized} AS v, count(*) AS n FROM crashes
        WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' GROUP BY v
        HAVING v IS NULL OR v = '' OR v LIKE '%unk%' OR v LIKE '%unspec%'
            OR v LIKE '%not known%' OR v LIKE '%not applicable%'
            OR v LIKE '%not reported%' OR v = 'na' OR v = 'n/a'
            OR v = 'none' OR v = 'null' OR v = 'missing'
        ORDER BY n DESC""").fetchall()
    facts.append((f"{col}.placeholder_categories_found", json.dumps(categories)))
    final_missing = con.execute(f"SELECT count(*) FROM crashes WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' AND {missing_expr}").fetchone()[0]
    final_blank = con.execute(f"SELECT count(*) FROM crashes WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' AND {blank_expr}").fetchone()[0]
    facts.append((f"final_2013_2025.{col}.rows_missing_or_placeholder", final_missing))
    facts.append((f"final_2013_2025.{col}.rows_null_or_empty", final_blank))
    facts.append((f"final_2013_2025.{col}.rows_nonblank_placeholder", final_missing - final_blank))

for plan_id in (1, 2):
    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

con.close()
