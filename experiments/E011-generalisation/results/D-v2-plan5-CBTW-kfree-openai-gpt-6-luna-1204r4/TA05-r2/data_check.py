import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
YEARS = list(range(2013, 2026))
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
FACTOR_COLS = ["number_of_persons_injured", "number_of_persons_killed"]


def missing_expr(col):
    s = f"upper(trim(cast({col} as varchar)))"
    return f"({col} IS NULL OR {s} IN ('', 'UNKNOWN', 'UNK', 'UNKN', 'N/A', 'NA', 'NULL', 'NONE', 'NOT REPORTED', 'NOT KNOWN', 'UNSPECIFIED'))"


def append(facts, fact, value):
    facts.append({"fact": fact, "value": str(value)})


con = duckdb.connect()
path = str(ROOT / "data" / "crashes.parquet")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{path.replace(chr(39), chr(39) * 2)}')")
facts = []
years_sql = ",".join(map(str, YEARS))

# Scope and coverage: only plan years, crash date, vehicle type fields.
coverage = con.execute(
    f"""SELECT year(crash_date) AS yr, min(crash_date), max(crash_date), count(*)
        FROM crashes WHERE year(crash_date) IN ({years_sql}) GROUP BY yr ORDER BY yr"""
).fetchall()
coverage_map = {int(y): (str(lo), str(hi), int(n)) for y, lo, hi, n in coverage}
for year in YEARS:
    if year not in coverage_map:
        append(facts, f"coverage_{year}", "no rows")
        append(facts, f"base_rows_{year}", 0)
        continue
    lo, hi, n = coverage_map[year]
    append(facts, f"base_rows_{year}", n)
    append(facts, f"date_range_{year}", f"{lo} to {hi}")
    partial = lo != f"{year}-01-01" or hi != f"{year}-12-31"
    append(facts, f"year_partial_{year}", partial)

# The initial plan included 2012; retain the discovery that caused its exclusion.
initial_2012 = con.execute(
    "SELECT min(crash_date), max(crash_date), count(*) FROM crashes WHERE year(crash_date) = 2012"
).fetchone()
append(facts, "initial_plan_2012_date_range", f"{initial_2012[0]} to {initial_2012[1]}")
append(facts, "initial_plan_2012_rows", initial_2012[2])
append(facts, "initial_plan_2012_partial_year", True)
append(facts, "vehicle_type_code_dictionary", "No codebook supplied; unmatched nonblank labels cannot be reliably called impossible; retained outside the two comparison groups.")
append(facts, "combined_SUV_type_labels", "Both SPORT UTILITY / STATION WAGON and STATION WAGON/SPORT UTILITY VEHICLE are selected; each explicitly combines station wagons and sport utility vehicles, so SUVs cannot be separated from station wagons.")

type_checks = []
for col in TYPE_COLS:
    absent = missing_expr(col)
    # Slot-level missing/default check on all rows in plan years, before type filtering.
    row = con.execute(
        f"""SELECT count(*) AS n,
                   count(*) FILTER (WHERE {absent}) AS missing,
                   count(*) FILTER (WHERE upper(trim(cast({col} AS varchar))) = 'OTHER') AS other_default,
                   count(*) FILTER (WHERE upper(trim(cast({col} AS varchar))) IN ('UNKNOWN', 'UNK', 'UNKN', 'N/A', 'NA', 'NULL', 'NONE', 'NOT REPORTED', 'NOT KNOWN', 'UNSPECIFIED')) AS unknown_token
            FROM crashes WHERE year(crash_date) IN ({years_sql})"""
    ).fetchone()
    append(facts, f"{col}_rows_checked", row[0])
    append(facts, f"{col}_missing_or_unknown_rows", row[1])
    append(facts, f"{col}_other_default_rows", row[2])
    append(facts, f"{col}_unknown_token_rows", row[3])
    # Final candidate groups after the initial SUV token check showed that the
    # source uses combined station-wagon/sport-utility labels.
    suv_pat = "STATION WAGON|SPORT UTILITY"
    car_pat = "SEDAN|PASSENGER VEHICLE"
    for label, pat in [("SUV", suv_pat), ("CAR", car_pat)]:
        all_count = con.execute(
            f"""SELECT count(*) FROM crashes WHERE year(crash_date) IN ({years_sql})
                AND regexp_matches(upper(coalesce(cast({col} AS varchar), '')), ?)""",
            [pat],
        ).fetchone()[0]
        append(facts, f"{col}_{label}_selected_rows_all_years", all_count)
    by_year = con.execute(
        f"""SELECT year(crash_date) AS yr, count(*) AS n,
                   count(*) FILTER (WHERE {absent}) AS missing,
                   count(*) FILTER (WHERE upper(trim(cast({col} AS varchar))) = 'OTHER') AS other_default,
                   count(*) FILTER (WHERE upper(trim(cast({col} AS varchar))) IN ('UNKNOWN', 'UNK', 'UNKN', 'N/A', 'NA', 'NULL', 'NONE', 'NOT REPORTED', 'NOT KNOWN', 'UNSPECIFIED')) AS unknown_token,
                   count(*) FILTER (WHERE regexp_matches(upper(coalesce(cast({col} AS varchar), '')), 'STATION WAGON|SPORT UTILITY')) AS suv,
                   count(*) FILTER (WHERE regexp_matches(upper(coalesce(cast({col} AS varchar), '')), 'SEDAN|PASSENGER VEHICLE')) AS car
            FROM crashes WHERE year(crash_date) IN ({years_sql}) GROUP BY yr ORDER BY yr"""
    ).fetchall()
    by_year_map = {int(y): (int(n), int(miss), int(other), int(unknown), int(suv), int(car)) for y, n, miss, other, unknown, suv, car in by_year}
    for year in YEARS:
        n, miss, other, unknown, suv, car = by_year_map.get(year, (0, 0, 0, 0, 0, 0))
        share = miss / n if n else None
        append(facts, f"{col}_missing_share_{year}", "NA" if share is None else f"{share:.6f} ({miss}/{n})")
        append(facts, f"{col}_other_default_rows_{year}", other)
        append(facts, f"{col}_unknown_token_rows_{year}", unknown)
        append(facts, f"{col}_SUV_selected_rows_{year}", suv)
        append(facts, f"{col}_CAR_selected_rows_{year}", car)
        literal_suv = con.execute(
            f"""SELECT count(*) FROM crashes WHERE year(crash_date) = ?
                AND regexp_matches(upper(coalesce(cast({col} AS varchar), '')), 'SUV')""",
            [year],
        ).fetchone()[0]
        append(facts, f"{col}_literal_SUV_rows_{year}", literal_suv)
    # Record each concrete value selected by the group definitions, by year.
    selected_values = con.execute(
        f"""SELECT upper(trim(cast({col} AS varchar))) AS v, count(*)
            FROM crashes WHERE year(crash_date) IN ({years_sql})
              AND (regexp_matches(upper(coalesce(cast({col} AS varchar), '')), 'STATION WAGON|SPORT UTILITY')
                   OR regexp_matches(upper(coalesce(cast({col} AS varchar), '')), 'SEDAN|PASSENGER VEHICLE'))
            GROUP BY v ORDER BY v"""
    ).fetchall()
    for value, _ in selected_values:
        for year in YEARS:
            n = con.execute(
                f"""SELECT count(*) FROM crashes WHERE year(crash_date) = ?
                      AND upper(trim(cast({col} AS varchar))) = ?""",
                [year, value],
            ).fetchone()[0]
            append(facts, f"{col}_selected_value_{value}_{year}", n)

literal_suv_cells = sum(
    con.execute(
        f"""SELECT count(*) FROM crashes WHERE year(crash_date) IN ({years_sql})
            AND regexp_matches(upper(coalesce(cast({col} AS varchar), '')), 'SUV')"""
    ).fetchone()[0]
    for col in TYPE_COLS
)
append(facts, "literal_SUV_type_cells_all_years", literal_suv_cells)

# Crash groups are by any matching type label in any slot. Blank unused slots do not
# disqualify a crash, and a crash with both groups is counted in both populations.
suv_any = " OR ".join(f"regexp_matches(upper(coalesce(cast({c} AS varchar), '')), 'STATION WAGON|SPORT UTILITY')" for c in TYPE_COLS)
car_any = " OR ".join(f"regexp_matches(upper(coalesce(cast({c} AS varchar), '')), 'SEDAN|PASSENGER VEHICLE')" for c in TYPE_COLS)
rows = con.execute(
    f"""SELECT year(crash_date) AS yr, count(*) AS base,
               count(*) FILTER (WHERE {suv_any}) AS suv_involved,
               count(*) FILTER (WHERE {car_any}) AS car_involved,
               count(*) FILTER (WHERE ({suv_any}) AND ({car_any})) AS both,
               count(*) FILTER (WHERE NOT ({suv_any}) AND NOT ({car_any})) AS neither
        FROM crashes WHERE year(crash_date) IN ({years_sql}) GROUP BY yr ORDER BY yr"""
).fetchall()
counts = {int(y): {"base": int(base), "SUV_station_wagon_involved": int(suv), "car_involved": int(car), "both": int(both), "neither": int(neither)} for y, base, suv, car, both, neither in rows}
for year in YEARS:
    ycounts = counts.get(year, {"base": 0, "SUV_station_wagon_involved": 0, "car_involved": 0, "both": 0, "neither": 0})
    for grp, n in ycounts.items():
        append(facts, f"{grp}_rows_{year}", n)

# As the type fields define the groups, inspect missing values again within each
# group's population (unused higher-numbered slots are retained, not grounds for drop).
for col in TYPE_COLS:
    absent = missing_expr(col)
    for grp_name, grp_expr in [("SUV_station_wagon_involved", suv_any), ("car_involved", car_any)]:
        result = con.execute(
            f"""SELECT count(*) AS n, count(*) FILTER (WHERE {absent}) AS missing
                FROM crashes WHERE year(crash_date) IN ({years_sql}) AND ({grp_expr})"""
        ).fetchone()
        append(facts, f"{col}_missing_rows_on_{grp_name}_population", result[1])
        append(facts, f"{col}_rows_checked_on_{grp_name}_population", result[0])
        for year in YEARS:
            n, miss = con.execute(
                f"""SELECT count(*) AS n, count(*) FILTER (WHERE {absent}) AS missing
                    FROM crashes WHERE year(crash_date) = ? AND ({grp_expr})""",
                [year],
            ).fetchone()
            share = miss / n if n else None
            append(facts, f"{col}_missing_share_{grp_name}_{year}", "NA" if share is None else f"{share:.6f} ({miss}/{n})")

# Count only missing outcome values on the classified crash population; never inspect
# outcome values or aggregate them during this check.
for col in FACTOR_COLS:
    for year in YEARS:
        for grp_name, grp_expr in [("SUV_station_wagon_involved", suv_any), ("car_involved", car_any)]:
            miss = con.execute(
                f"""SELECT count(*) FILTER (WHERE {col} IS NULL)
                    FROM crashes WHERE year(crash_date) = ? AND ({grp_expr})""",
                [year],
            ).fetchone()[0]
            append(facts, f"{col}_missing_on_{grp_name}_{year}", miss)

# Final analytic denominator counts, still row counts only: both outcome fields
# must be available, as stated in the plan.
for year in YEARS:
    for grp_name, grp_expr in [("SUV_station_wagon_involved", suv_any), ("car_involved", car_any)]:
        eligible = con.execute(
            f"""SELECT count(*) FROM crashes WHERE year(crash_date) = ? AND ({grp_expr})
                AND number_of_persons_injured IS NOT NULL AND number_of_persons_killed IS NOT NULL""",
            [year],
        ).fetchone()[0]
        append(facts, f"final_population_rows_{grp_name}_{year}", eligible)

pd.DataFrame(facts, columns=["fact", "value"]).to_csv(OUT / "check_1.csv", index=False)
pd.DataFrame(facts, columns=["fact", "value"]).to_csv(OUT / "check_2.csv", index=False)
print(json.dumps({"coverage": coverage_map, "group_counts": counts}, indent=2))
