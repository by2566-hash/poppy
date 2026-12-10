import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
FACTOR_COLUMNS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = "('','UNSPECIFIED','UNKNOWN','NOT KNOWN','N/A','NA','NONE','NULL','UNDEFINED','NOT PROVIDED','NOT REPORTED')"


def qid(name):
    return '"' + name.replace('"', '""') + '"'


con = duckdb.connect()
parquet_literal = "'" + str(PARQUET).replace("'", "''") + "'"
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet({parquet_literal})")
total_rows = con.execute("SELECT count(*) FROM crashes").fetchone()[0]
null_dates = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
year_stats = con.execute(
    """SELECT year(crash_date) AS yr, count(*) AS n,
              min(crash_date) AS first_date, max(crash_date) AS last_date
       FROM crashes WHERE crash_date IS NOT NULL GROUP BY yr ORDER BY yr"""
).fetchall()
file_years = [row[0] for row in year_stats]
if not file_years:
    raise RuntimeError("No nonmissing crash_date values; no analysis years are available")
analysis_stats = [
    row for row in year_stats
    if row[1] and row[2].isoformat() == f"{row[0]}-01-01" and row[3].isoformat() == f"{row[0]}-12-31"
]
analysis_years = [row[0] for row in analysis_stats]
year_predicate = "year(crash_date) IN (" + ",".join(str(y) for y in analysis_years) + ")"
if not analysis_years:
    raise RuntimeError("No complete calendar years are available")

facts_by_id = {1: [], 2: []}
for facts in facts_by_id.values():
    facts.append(("all_crashes_in_file", total_rows))
    facts.append(("crashes_missing_crash_date", null_dates))
    facts.append(("file_years", ",".join(str(y) for y in file_years)))
    facts.append(("analysis_years_final_complete_years", ",".join(str(y) for y in analysis_years)))
for yr, n, first_date, last_date in year_stats:
    jan1 = f"{yr}-01-01"
    dec31 = f"{yr}-12-31"
    partial = first_date.isoformat() > jan1 or last_date.isoformat() < dec31
    for facts in facts_by_id.values():
        facts.extend([
            (f"year_{yr}_crashes_with_date", n),
            (f"year_{yr}_first_crash_date", first_date.isoformat()),
            (f"year_{yr}_last_crash_date", last_date.isoformat()),
            (f"year_{yr}_partial_by_date_bounds", str(partial).lower()),
        ])

for yr, n, first_date, last_date in analysis_stats:
    for facts in facts_by_id.values():
        facts.append((f"final_period_year_{yr}_crashes_with_date", n))

for col in FACTOR_COLUMNS:
    missing = con.execute(
        f"""SELECT count(*) FROM crashes WHERE {year_predicate}
            AND ({qid(col)} IS NULL OR upper(trim({qid(col)})) IN {UNKNOWN})"""
    ).fetchone()[0]
    blank = con.execute(
        f"""SELECT count(*) FROM crashes WHERE {year_predicate}
            AND {qid(col)} IS NOT NULL AND trim({qid(col)}) = ''"""
    ).fetchone()[0]
    unspecified = con.execute(
        f"""SELECT count(*) FROM crashes WHERE {year_predicate}
            AND upper(trim({qid(col)})) = 'UNSPECIFIED'"""
    ).fetchone()[0]
    for facts in facts_by_id.values():
        facts.extend([
            (f"{col}_missing_or_unknown_rows_in_analysis_years", missing),
            (f"{col}_blank_rows_in_analysis_years", blank),
            (f"{col}_unspecified_rows_in_analysis_years", unspecified),
            (f"{col}_impossible_label_check", "not independently testable: schema supplies no allowed-value vocabulary"),
        ])

for plan_id, facts in facts_by_id.items():
    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
