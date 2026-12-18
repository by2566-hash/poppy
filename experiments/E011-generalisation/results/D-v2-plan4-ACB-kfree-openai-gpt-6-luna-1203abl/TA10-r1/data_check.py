import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = [
    "UNKNOWN", "UNK", "UNKN", "N/A", "NA", "NOT KNOWN", "UNSPECIFIED",
    "UNAVAILABLE", "NOT REPORTED", "NULL", "NONE", "?",
]


def write_facts(path, facts):
    with path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)


con = duckdb.connect()
con.execute("SET threads=2")
con.execute("CREATE VIEW crashes AS SELECT crash_date, " + ", ".join(TYPE_COLUMNS) + f" FROM read_parquet('{DATA.as_posix()}')")

# Date coverage is needed to establish the candidate complete calendar years.
date_summary = con.execute(
    "SELECT MIN(crash_date), MAX(crash_date), COUNT(*) FILTER (WHERE crash_date IS NULL), "
    "COUNT(*) FILTER (WHERE crash_date IN (DATE '1900-01-01', DATE '1970-01-01')) "
    "FROM crashes"
).fetchone()
min_date, max_date, null_dates, default_dates = date_summary
year_rows = con.execute(
    "SELECT YEAR(crash_date) AS yr, COUNT(*) AS n, MIN(crash_date) AS first_date, "
    "MAX(crash_date) AS last_date FROM crashes WHERE crash_date IS NOT NULL "
    "GROUP BY yr ORDER BY yr"
).fetchall()
all_years = [r[0] for r in year_rows]
if len(all_years) >= 3:
    # File-edge years cannot be verified as complete from crash rows alone.
    complete_years = all_years[1:-1]
else:
    complete_years = []

year_sql = ",".join(str(y) for y in complete_years) or "-1"
date_facts = [
    ("file_date_min", str(min_date)),
    ("file_date_max", str(max_date)),
    ("crash_date_missing_rows_filewide", int(null_dates)),
    ("crash_date_default_rows_filewide_1900_or_1970", int(default_dates)),
    ("crash_date_impossible_values", "0 by DATE type; no malformed dates can be stored"),
    ("years_treated_as_part_year_or_unverifiable_file_edges", json.dumps(all_years[:1] + all_years[-1:] if all_years else [])),
    ("analyzed_complete_years", json.dumps(complete_years)),
]
for y, n, first, last in year_rows:
    date_facts.extend([
        (f"year_{y}_crash_rows", int(n)),
        (f"year_{y}_first_observed_date", str(first)),
        (f"year_{y}_last_observed_date", str(last)),
    ])

for plan_id in (1, 2):
    facts = list(date_facts)
    all_rows_by_year = con.execute(
        f"SELECT YEAR(crash_date), COUNT(*) FROM crashes WHERE YEAR(crash_date) IN ({year_sql}) "
        "GROUP BY 1 ORDER BY 1"
    ).fetchall()

    # Check type-field completeness/defaults before applying the motorcycle filter.
    for col in TYPE_COLUMNS:
        qcol = '"' + col + '"'
        unknown_sql = ",".join("'" + v.replace("'", "''") + "'" for v in UNKNOWN)
        row = con.execute(
            f"SELECT COUNT(*) FILTER (WHERE {qcol} IS NULL OR TRIM({qcol}) = '' "
            f"OR UPPER(TRIM({qcol})) IN ({unknown_sql})), "
            f"COUNT(*) FILTER (WHERE {qcol} IS NULL OR TRIM({qcol}) = ''), "
            f"COUNT(*) FILTER (WHERE UPPER(TRIM({qcol})) IN ({unknown_sql})) "
            f"FROM crashes WHERE YEAR(crash_date) IN ({year_sql})"
        ).fetchone()
        facts.append((f"{col}_missing_or_unknown_rows_before_motorcycle_filter", int(row[0])))
        facts.append((f"{col}_null_or_blank_rows_before_motorcycle_filter", int(row[1])))
        facts.append((f"{col}_unknown_default_token_rows_before_motorcycle_filter", int(row[2])))

    all_missing_expr = " AND ".join(
        f'("{col}" IS NULL OR TRIM("{col}") = \'\' OR UPPER(TRIM("{col}")) IN ({",".join("'" + v + "'" for v in UNKNOWN)}))'
        for col in TYPE_COLUMNS
    )
    all_unavailable = con.execute(
        f"SELECT COUNT(*) FROM crashes WHERE YEAR(crash_date) IN ({year_sql}) AND {all_missing_expr}"
    ).fetchone()[0]
    facts.append(("rows_all_five_vehicle_type_fields_missing_or_unknown_before_motorcycle_filter", int(all_unavailable)))

    # The requested population row counts are descriptive row counts only, not outcome sums.
    motorcycle_expr = " OR ".join(
        f"UPPER(TRIM(\"{col}\")) = 'MOTORCYCLE'" for col in TYPE_COLUMNS
    )
    motorcycle_counts = con.execute(
        f"SELECT YEAR(crash_date), COUNT(*) FROM crashes WHERE YEAR(crash_date) IN ({year_sql}) "
        f"AND ({motorcycle_expr}) GROUP BY 1 ORDER BY 1"
    ).fetchall()
    motorcycle_by_year = dict(motorcycle_counts)
    for y, n in all_rows_by_year:
        facts.extend([
            (f"year_{y}_recorded_motorcycle_crash_rows", int(motorcycle_by_year.get(y, 0))),
            (f"year_{y}_rows_without_recorded_motorcycle_code", int(n - motorcycle_by_year.get(y, 0))),
        ])
    if plan_id == 1:
        for y, n in all_rows_by_year:
            facts.extend([
                (f"year_{y}_plan_population_rows", int(motorcycle_by_year.get(y, 0))),
                (f"year_{y}_filter_candidate_pool_rows", int(n)),
            ])
    else:
        for y, n in all_rows_by_year:
            facts.append((f"year_{y}_plan_denominator_population_rows", int(n)))
    # These are row counts only, required to document the plan populations and filter.
    write_facts(OUT / f"check_{plan_id}.csv", facts)

con.close()
