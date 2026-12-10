import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
PARQUET = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
INJURY_COLS = ["number_of_persons_injured", "number_of_persons_killed"]
SUV_RE = r"(?i)(SUV|SPORT\s*UTILITY|STATION\s*WAGON)"
CAR_RE = r"(?i)SEDAN"
MISSING_RE = r"(?i)^(|unknown|unk|unspecified|not known|not reported|n/?a|none|null|other|0|-) $"


def quote(name):
    return '"' + name.replace('"', '""') + '"'


con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{PARQUET.as_posix()}')")
facts = []


def add(fact, value):
    facts.append((fact, str(value)))


years = con.execute(
    "SELECT year(crash_date) AS yr, count(*) AS n, min(crash_date), max(crash_date) "
    "FROM crashes WHERE crash_date IS NOT NULL GROUP BY yr ORDER BY yr"
).fetchall()
year_list = [int(row[0]) for row in years]
add("years_with_nonnull_crash_date", ", ".join(map(str, year_list)))
if years:
    add("crashes_with_null_crash_date", con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0])
for year, n, first, last in years:
    add(f"year_{year}_date_coverage", f"{first} through {last}; {n} rows")

# Plan population counts use recognized vehicle labels only; outcome completeness is
# measured separately below without inspecting outcome values.
unpivot_types = ", ".join(
    f"{quote(col)} AS value" for col in TYPE_COLS
)
type_union = " UNION ALL ".join(
    f"SELECT collision_id, crash_date, {quote(col)} AS value FROM crashes" for col in TYPE_COLS
)
type_presence = f"""
WITH types AS ({type_union}), presence AS (
 SELECT collision_id,
        bool_or(regexp_matches(coalesce(trim(value), ''), '{SUV_RE}')) AS has_suv,
        bool_or(regexp_matches(coalesce(trim(value), ''), '{CAR_RE}')) AS has_car
 FROM types GROUP BY collision_id
), outcomes AS (
 SELECT collision_id,
        ({quote(INJURY_COLS[0])} IS NULL OR {quote(INJURY_COLS[1])} IS NULL) AS outcome_missing
 FROM crashes
)
SELECT year(c.crash_date) AS yr,
       count(*) AS all_crashes,
       count(*) FILTER (WHERE p.has_suv AND NOT p.has_car) AS suv_only,
       count(*) FILTER (WHERE p.has_car AND NOT p.has_suv) AS car_only,
       count(*) FILTER (WHERE p.has_suv AND p.has_car) AS both,
       count(*) FILTER (WHERE NOT p.has_suv AND NOT p.has_car) AS neither,
       count(*) FILTER (WHERE p.has_suv AND NOT p.has_car AND NOT o.outcome_missing) AS suv_only_outcome_complete,
       count(*) FILTER (WHERE p.has_car AND NOT p.has_suv AND NOT o.outcome_missing) AS car_only_outcome_complete
FROM crashes c JOIN presence p USING (collision_id) JOIN outcomes o USING (collision_id)
WHERE c.crash_date IS NOT NULL GROUP BY yr ORDER BY yr
"""
population_by_year = con.execute(type_presence).fetchall()
add("plan_population_counts_by_year", "year, all crashes, SUV-only, car-only, both, neither, SUV-only outcome complete, car-only outcome complete")
for row in population_by_year:
    add(f"year_{row[0]}_population_counts", ", ".join(map(str, row[1:])))

for col in TYPE_COLS:
    raw = quote(col)
    missing_expr = f"({raw} IS NULL OR trim(cast({raw} AS VARCHAR)) = '' OR regexp_matches(trim(cast({raw} AS VARCHAR)), '(?i)^(unknown|unk|unspecified|not known|not reported|n/?a|none|null|other|0|-)$'))"
    summary = con.execute(
        f"SELECT count(*) AS n, count(*) FILTER (WHERE {missing_expr}) AS missing "
        f"FROM crashes WHERE crash_date IS NOT NULL"
    ).fetchone()
    add(f"{col}_missing_or_placeholder_rows_all_years", f"{summary[1]} / {summary[0]} ({summary[1]/summary[0]:.6%})")
    per_year = con.execute(
        f"SELECT year(crash_date), count(*), count(*) FILTER (WHERE {missing_expr}) "
        f"FROM crashes WHERE crash_date IS NOT NULL GROUP BY 1 ORDER BY 1"
    ).fetchall()
    for yr, n, missing in per_year:
        add(f"{col}_year_{yr}_missing_or_placeholder", f"{missing} / {n} ({missing/n:.6%})")
    values = con.execute(
        f"SELECT trim(cast({raw} AS VARCHAR)) AS value, count(*) AS n "
        f"FROM crashes WHERE crash_date IS NOT NULL AND NOT {missing_expr} "
        f"AND (regexp_matches(trim(cast({raw} AS VARCHAR)), '{SUV_RE}') "
        f"OR regexp_matches(trim(cast({raw} AS VARCHAR)), '{CAR_RE}')) "
        f"GROUP BY value ORDER BY value"
    ).fetchall()
    add(f"{col}_SUV_or_sedan_labels_found", "; ".join(f"{v!r}: {n}" for v, n in values) or "none")
    for value, n in values:
        counts = con.execute(
            f"SELECT year(crash_date), count(*) FROM crashes "
            f"WHERE crash_date IS NOT NULL AND trim(cast({raw} AS VARCHAR)) = ? "
            f"GROUP BY 1 ORDER BY 1", [value]
        ).fetchall()
        for yr, count in counts:
            add(f"{col}_year_{yr}_selected_label_{value}", count)

# Grouping-column missingness on the planned comparison population (rows assigned
# exclusively to one of the two target groups, with complete outcome fields).
population_type_check = f"""
WITH types AS ({type_union}), presence AS (
 SELECT collision_id,
        bool_or(regexp_matches(coalesce(trim(value), ''), '{SUV_RE}')) AS has_suv,
        bool_or(regexp_matches(coalesce(trim(value), ''), '{CAR_RE}')) AS has_car
 FROM types GROUP BY collision_id
), population AS (
 SELECT c.*, p.has_suv, p.has_car
 FROM crashes c JOIN presence p USING (collision_id)
 WHERE c.crash_date IS NOT NULL AND p.has_suv <> p.has_car
   AND c.number_of_persons_injured IS NOT NULL AND c.number_of_persons_killed IS NOT NULL
)
SELECT 1
"""
for col in TYPE_COLS:
    raw = quote(col)
    missing_expr = f"({raw} IS NULL OR trim(cast({raw} AS VARCHAR)) = '' OR regexp_matches(trim(cast({raw} AS VARCHAR)), '(?i)^(unknown|unk|unspecified|not known|not reported|n/?a|none|null|other|0|-)$'))"
    for group_filter, group_name in [("has_suv", "SUV_only"), ("has_car", "car_only")]:
        n, missing = con.execute(
            f"WITH {population_type_check.split('WITH ', 1)[1].rsplit('SELECT 1', 1)[0]} "
            f"SELECT count(*), count(*) FILTER (WHERE {missing_expr}) FROM population WHERE {group_filter}"
        ).fetchone()
        add(f"{col}_{group_name}_population_missing_or_placeholder_rows", f"{missing} / {n} ({missing/n:.6%})" if n else "0 / 0")
        by_year = con.execute(
            f"WITH {population_type_check.split('WITH ', 1)[1].rsplit('SELECT 1', 1)[0]} "
            f"SELECT year(crash_date), count(*), count(*) FILTER (WHERE {missing_expr}) "
            f"FROM population WHERE {group_filter} GROUP BY 1 ORDER BY 1"
        ).fetchall()
        for yr, yn, ym in by_year:
            add(f"{col}_{group_name}_year_{yr}_population_missing_or_placeholder", f"{ym} / {yn} ({ym/yn:.6%})")

# Record the same checks for the final, complete-year population selected after
# the initial data check identified a vehicle-label transition and a partial 2026.
final_year_rows = [row for row in population_by_year if 2017 <= int(row[0]) <= 2025]
add("final_plan_years", "2017-2025 inclusive; complete calendar years")
add("crashes_2012_through_2016_excluded_for_type_label_transition", sum(row[1] for row in years if 2012 <= int(row[0]) <= 2016))
add("crashes_2026_excluded_as_partial_year", next(row[1] for row in years if int(row[0]) == 2026))
add("final_plan_population_totals",
    f"all crashes={sum(row[1] for row in final_year_rows)}; SUV-only={sum(row[2] for row in final_year_rows)}; sedan-only={sum(row[3] for row in final_year_rows)}; both={sum(row[4] for row in final_year_rows)}; neither={sum(row[5] for row in final_year_rows)}; SUV-only outcome-complete={sum(row[6] for row in final_year_rows)}; sedan-only outcome-complete={sum(row[7] for row in final_year_rows)}")
for row in final_year_rows:
    add(f"final_plan_year_{row[0]}_population_counts", f"all crashes={row[1]}; SUV-only={row[2]}; sedan-only={row[3]}; both={row[4]}; neither={row[5]}; SUV-only outcome-complete={row[6]}; sedan-only outcome-complete={row[7]}")
for col in TYPE_COLS:
    raw = quote(col)
    missing_expr = f"({raw} IS NULL OR trim(cast({raw} AS VARCHAR)) = '' OR regexp_matches(trim(cast({raw} AS VARCHAR)), '(?i)^(unknown|unk|unspecified|not known|not reported|n/?a|none|null|other|0|-)$'))"
    for group_filter, group_name in [("has_suv", "SUV_only"), ("has_car", "car_only")]:
        n, missing = con.execute(
            f"WITH {population_type_check.split('WITH ', 1)[1].rsplit('SELECT 1', 1)[0]} "
            f"SELECT count(*), count(*) FILTER (WHERE {missing_expr}) FROM population "
            f"WHERE {group_filter} AND year(crash_date) BETWEEN 2017 AND 2025"
        ).fetchone()
        add(f"final_plan_{col}_{group_name}_missing_or_placeholder_rows", f"{missing} / {n} ({missing/n:.6%})" if n else "0 / 0")

for col in INJURY_COLS:
    n, missing = con.execute(
        f"SELECT count(*), count(*) FILTER (WHERE {quote(col)} IS NULL) FROM crashes "
        "WHERE crash_date >= DATE '2017-01-01' AND crash_date < DATE '2026-01-01'"
    ).fetchone()
    add(f"final_plan_{col}_missing_rows_before_outcome_filter", f"{missing} / {n}")

for col in INJURY_COLS:
    n, missing = con.execute(
        f"SELECT count(*), count(*) FILTER (WHERE {quote(col)} IS NULL) "
        "FROM crashes WHERE crash_date IS NOT NULL"
    ).fetchone()
    add(f"{col}_missing_rows_all_years", f"{missing} / {n}")
    for yr, yn, ym in con.execute(
        f"SELECT year(crash_date), count(*), count(*) FILTER (WHERE {quote(col)} IS NULL) "
        "FROM crashes WHERE crash_date IS NOT NULL GROUP BY 1 ORDER BY 1"
    ).fetchall():
        add(f"{col}_year_{yr}_missing_rows", f"{ym} / {yn}")

for path in (OUT / "check_1.csv", OUT / "check_2.csv"):
    with path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

print(f"Wrote {len(facts)} check facts for each plan")
print("Years:", years)
print("Population by year:", population_by_year)
