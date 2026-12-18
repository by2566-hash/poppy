import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
OUTCOME_COLS = [
    "number_of_persons_injured",
    "number_of_persons_killed",
    "number_of_pedestrians_injured",
    "number_of_pedestrians_killed",
    "number_of_cyclist_injured",
    "number_of_cyclist_killed",
    "number_of_motorist_injured",
    "number_of_motorist_killed",
]
UNKNOWN = "'', 'unknown', 'unspecified', 'not reported', 'n/a', 'na', 'null', 'none', 'not applicable', '-'"
SUV = "SPORT UTILITY / STATION WAGON"
CAR = "PASSENGER VEHICLE"


def sql_identifier(name):
    return '"' + name.replace('"', '""') + '"'


def main():
    con = duckdb.connect()
    con.execute("SET preserve_insertion_order = true")
    source = "read_parquet(?)"
    # The checks use only crash_date, the five planned vehicle-type filters, and
    # outcome-column missingness within the planned SUV/car populations.
    all_years = con.execute(
        f"SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS yr, COUNT(*) AS n, "
        f"MIN(crash_date) AS first_date, MAX(crash_date) AS last_date "
        f"FROM {source} GROUP BY yr ORDER BY yr",
        [str(PARQUET)],
    ).df()
    rows = []
    year_expr = "EXTRACT(YEAR FROM crash_date)::INTEGER"
    suv_tests = [f"UPPER(TRIM(COALESCE({sql_identifier(c)}, ''))) = '{SUV}'" for c in TYPE_COLS]
    car_tests = [f"UPPER(TRIM(COALESCE({sql_identifier(c)}, ''))) = '{CAR}'" for c in TYPE_COLS]
    suv_any = "(" + " OR ".join(suv_tests) + ")"
    car_any = "(" + " OR ".join(car_tests) + ")"
    eligible = f"({suv_any} OR {car_any})"
    total = int(all_years["n"].sum())
    rows.append(("all_crash_rows_in_available_years", total))
    rows.append(("year_coverage_first_date", str(all_years.first_date.min())))
    rows.append(("year_coverage_last_date", str(all_years.last_date.max())))
    for rec in all_years.itertuples(index=False):
        yr = int(rec.yr)
        rows.append((f"year_{yr}_all_crash_rows", int(rec.n)))
        rows.append((f"year_{yr}_first_date", str(rec.first_date)))
        rows.append((f"year_{yr}_last_date", str(rec.last_date)))
        start, end = pd.Timestamp(year=yr, month=1, day=1), pd.Timestamp(year=yr, month=12, day=31)
        first = pd.Timestamp(rec.first_date).date()
        last = pd.Timestamp(rec.last_date).date()
        rows.append((f"year_{yr}_coverage", "full calendar year" if first == start.date() and last == end.date() else "partial calendar year"))

    for label, test in [("SUV", suv_any), ("regular_car_proxy", car_any), ("SUV_or_regular_car_union", eligible)]:
        count = con.execute(
            f"SELECT COUNT(*) FROM {source} WHERE {test}", [str(PARQUET)]
        ).fetchone()[0]
        rows.append((f"population_rows_{label}_all_years", int(count)))
        annual = con.execute(
            f"SELECT {year_expr} AS yr, COUNT(*) AS n FROM {source} WHERE {test} GROUP BY yr ORDER BY yr",
            [str(PARQUET)],
        ).fetchall()
        for yr, n in annual:
            rows.append((f"population_rows_{label}_{int(yr)}", int(n)))

    for col in TYPE_COLS:
        quoted = sql_identifier(col)
        miss_expr = f"({quoted} IS NULL OR LOWER(TRIM({quoted})) IN ({UNKNOWN}))"
        count, missing = con.execute(
            f"SELECT COUNT(*), COUNT(*) FILTER (WHERE {miss_expr}) FROM {source}",
            [str(PARQUET)],
        ).fetchone()
        rows.append((f"{col}_all_year_rows_checked", int(count)))
        rows.append((f"{col}_missing_or_unknown_rows_all_years", int(missing)))
        rows.append((f"{col}_missing_or_unknown_share_all_years", float(missing / count if count else 0)))
        rows.append((f"{col}_impossible_value_assessment", "not determinable from provided schema: no allowed-value codebook; non-target category values treated as other vehicle types"))
        default_n = con.execute(
            f"SELECT COUNT(*) FROM {source} WHERE UPPER(TRIM(COALESCE({quoted}, ''))) IN ('UNKNOWN', 'UNSPECIFIED', 'NOT REPORTED', 'N/A', 'NA', 'NULL', 'NONE', 'NOT APPLICABLE', '-')",
            [str(PARQUET)],
        ).fetchone()[0]
        rows.append((f"{col}_placeholder_default_rows_all_years", int(default_n)))
        selected = con.execute(
            f"SELECT UPPER(TRIM({quoted})) AS val, COUNT(*) AS n FROM {source} "
            f"WHERE UPPER(TRIM(COALESCE({quoted}, ''))) IN ('{SUV}', '{CAR}') GROUP BY val ORDER BY val",
            [str(PARQUET)],
        ).fetchall()
        for val, n in selected:
            rows.append((f"{col}_selected_value_{val}_all_years", int(n)))
        annual = con.execute(
            f"SELECT {year_expr} AS yr, COUNT(*) AS n, COUNT(*) FILTER (WHERE {miss_expr}) AS missing "
            f"FROM {source} GROUP BY yr ORDER BY yr",
            [str(PARQUET)],
        ).fetchall()
        for yr, n, missing in annual:
            rows.append((f"{col}_missing_or_unknown_share_{int(yr)}", float(missing / n if n else 0)))
            for val in [SUV, CAR]:
                count_val = con.execute(
                    f"SELECT COUNT(*) FROM {source} WHERE {year_expr} = ? "
                    f"AND UPPER(TRIM({quoted})) = ?",
                    [str(PARQUET), int(yr), val],
                ).fetchone()[0]
                rows.append((f"{col}_value_{val}_{int(yr)}", int(count_val)))

    for col in OUTCOME_COLS:
        quoted = sql_identifier(col)
        missing = con.execute(
            f"SELECT COUNT(*) FROM {source} WHERE {eligible} AND {quoted} IS NULL",
            [str(PARQUET)],
        ).fetchone()[0]
        rows.append((f"{col}_missing_rows_in_planned_union_population", int(missing)))

    # Revised final-plan population: use the stable 2017-2025 vocabulary only.
    # The data check above showed that the original exact labels largely vanish
    # after 2016; current labels below identify a combined SUV/station-wagon
    # category and sedan body styles, rather than vehicle-specific assignments.
    plan_filter = "crash_date >= DATE '2017-01-01' AND crash_date < DATE '2026-01-01'"
    suv_codes = ["STATION WAGON/SPORT UTILITY VEHICLE"]
    car_codes = ["SEDAN", "4 DR SEDAN", "2 DR SEDAN"]

    def code_match(codes):
        return "(" + " OR ".join(
            f"UPPER(TRIM(COALESCE({sql_identifier(col)}, ''))) IN ({', '.join(repr(x) for x in codes)})"
            for col in TYPE_COLS
        ) + ")"

    final_groups = {
        "SUV_station_wagon_proxy": code_match(suv_codes),
        "regular_car_sedan_proxy": code_match(car_codes),
    }
    complete_outcomes = (
        "number_of_persons_injured IS NOT NULL AND "
        "number_of_persons_killed IS NOT NULL"
    )
    for label, test in final_groups.items():
        n = con.execute(
            f"SELECT COUNT(*) FROM {source} WHERE {plan_filter} AND {test}", [str(PARQUET)]
        ).fetchone()[0]
        rows.append((f"final_plan_population_rows_{label}_2017_2025", int(n)))
        annual = con.execute(
            f"SELECT {year_expr} AS yr, COUNT(*) AS n FROM {source} "
            f"WHERE {plan_filter} AND {test} GROUP BY yr ORDER BY yr",
            [str(PARQUET)],
        ).fetchall()
        for yr, n_year in annual:
            rows.append((f"final_plan_population_rows_{label}_{int(yr)}", int(n_year)))
        dropped = con.execute(
            f"SELECT COUNT(*) FROM {source} WHERE {plan_filter} AND {test} AND NOT ({complete_outcomes})",
            [str(PARQUET)],
        ).fetchone()[0]
        rows.append((f"final_plan_rows_dropped_missing_outcome_{label}_2017_2025", int(dropped)))
        usable_annual = con.execute(
            f"SELECT {year_expr} AS yr, COUNT(*) AS n FROM {source} WHERE {plan_filter} "
            f"AND {test} AND {complete_outcomes} GROUP BY yr ORDER BY yr",
            [str(PARQUET)],
        ).fetchall()
        for yr, n_year in usable_annual:
            rows.append((f"final_plan_usable_rows_{label}_{int(yr)}", int(n_year)))
        rows.append((f"final_plan_usable_rows_{label}_2017_2025", sum(int(n_year) for _, n_year in usable_annual)))

    final_union = "(" + " OR ".join(final_groups.values()) + ")"
    n_union = con.execute(
        f"SELECT COUNT(*) FROM {source} WHERE {plan_filter} AND {final_union}",
        [str(PARQUET)],
    ).fetchone()[0]
    rows.append(("final_plan_population_rows_union_2017_2025", int(n_union)))
    annual_all = con.execute(
        f"SELECT {year_expr} AS yr, COUNT(*) AS n FROM {source} WHERE {plan_filter} GROUP BY yr ORDER BY yr",
        [str(PARQUET)],
    ).fetchall()
    rows.append(("final_plan_all_crash_rows_2017_2025", sum(int(n) for _, n in annual_all)))
    for yr, n_year in annual_all:
        n_without = con.execute(
            f"SELECT COUNT(*) FROM {source} WHERE {year_expr} = ? AND NOT {final_union}",
            [str(PARQUET), int(yr)],
        ).fetchone()[0]
        rows.append((f"final_plan_rows_without_selected_vehicle_class_{int(yr)}", int(n_without)))
    rows.append((
        "final_plan_rows_without_selected_vehicle_class_2017_2025",
        sum(
            int(con.execute(
                f"SELECT COUNT(*) FROM {source} WHERE {year_expr} = ? AND NOT {final_union}",
                [str(PARQUET), int(yr)],
            ).fetchone()[0])
            for yr, _ in annual_all
        ),
    ))
    dropped_union = con.execute(
        f"SELECT COUNT(*) FROM {source} WHERE {plan_filter} AND {final_union} AND NOT ({complete_outcomes})",
        [str(PARQUET)],
    ).fetchone()[0]
    rows.append(("final_plan_rows_dropped_missing_outcome_union_2017_2025", int(dropped_union)))

    for col in TYPE_COLS:
        quoted = sql_identifier(col)
        miss_expr = f"({quoted} IS NULL OR LOWER(TRIM({quoted})) IN ({UNKNOWN}))"
        n, missing = con.execute(
            f"SELECT COUNT(*), COUNT(*) FILTER (WHERE {miss_expr}) FROM {source} WHERE {plan_filter}",
            [str(PARQUET)],
        ).fetchone()
        rows.append((f"final_plan_{col}_rows_checked_2017_2025", int(n)))
        rows.append((f"final_plan_{col}_missing_or_unknown_rows_2017_2025", int(missing)))
        rows.append((f"final_plan_{col}_missing_or_unknown_share_2017_2025", float(missing / n if n else 0)))
        for yr in range(2017, 2026):
            n_year, missing_year = con.execute(
                f"SELECT COUNT(*), COUNT(*) FILTER (WHERE {miss_expr}) FROM {source} "
                f"WHERE {year_expr} = ?",
                [str(PARQUET), yr],
            ).fetchone()
            rows.append((f"final_plan_{col}_missing_or_unknown_share_{yr}", float(missing_year / n_year if n_year else 0)))
            for code in sorted(set(suv_codes + car_codes)):
                n_code = con.execute(
                    f"SELECT COUNT(*) FROM {source} WHERE {year_expr} = ? "
                    f"AND UPPER(TRIM({quoted})) = ?",
                    [str(PARQUET), yr, code],
                ).fetchone()[0]
                rows.append((f"final_plan_{col}_value_{code}_{yr}", int(n_code)))

    for col in OUTCOME_COLS:
        quoted = sql_identifier(col)
        for label, test in [*final_groups.items(), ("union", final_union)]:
            missing = con.execute(
                f"SELECT COUNT(*) FROM {source} WHERE {plan_filter} AND {test} AND {quoted} IS NULL",
                [str(PARQUET)],
            ).fetchone()[0]
            rows.append((f"final_plan_{col}_missing_rows_{label}_2017_2025", int(missing)))

    for idx in [1, 2]:
        pd.DataFrame(rows, columns=["fact", "value"]).to_csv(OUT / f"check_{idx}.csv", index=False)


if __name__ == "__main__":
    main()
