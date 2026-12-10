import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
PARQUET = str(ROOT / "data" / "crashes.parquet")
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = ("", "UNKNOWN", "UNSPECIFIED", "N/A", "NA", "NOT REPORTED", "NOT KNOWN")
DEFAULT = ("UNKNOWN", "UNSPECIFIED", "N/A", "NA", "NOT REPORTED", "NOT KNOWN", "OTHER")


def quoted(values):
    return ", ".join("'" + value.replace("'", "''") + "'" for value in values)


def main():
    con = duckdb.connect()
    types = ", ".join(f'"{col}"' for col in TYPE_COLS)
    parquet_sql = PARQUET.replace("'", "''")
    con.execute(
        f"CREATE VIEW crashes AS SELECT crash_date, {types} FROM read_parquet('{parquet_sql}')"
    )
    dates = con.execute(
        "SELECT min(crash_date), max(crash_date), count(*) FILTER (WHERE crash_date IS NULL), "
        "count(*) FILTER (WHERE crash_date IN (DATE '1900-01-01', DATE '1970-01-01')) "
        "FROM crashes"
    ).fetchone()
    min_date, max_date, no_date, default_dates = dates
    if min_date is None:
        raise RuntimeError("No usable crash dates found")
    first_partial = min_date.month != 1 or min_date.day != 1
    last_partial = max_date.month != 12 or max_date.day != 31
    start_year = min_date.year + int(first_partial)
    end_year = max_date.year - int(last_partial)
    year_filter = f"crash_date >= DATE '{start_year}-01-01' AND crash_date < DATE '{end_year + 1}-01-01'"
    motor_expr = " OR ".join(
        f"contains(upper(trim(coalesce(\"{col}\", ''))), 'MOTORCYCLE')" for col in TYPE_COLS
    )
    facts_by_plan = {}
    for plan_id in (1, 2):
        # Both final plans use all police-reported crashes as their annual source population.
        predicate = "TRUE"
        scope = f"({year_filter}) AND ({predicate})"
        facts = []
        population_n = con.execute(f"SELECT count(*) FROM crashes WHERE {scope}").fetchone()[0]
        facts.append(("population_rows_in_plan_years", population_n))
        per_year = con.execute(
            f"SELECT year(crash_date), count(*) FROM crashes WHERE {scope} GROUP BY 1 ORDER BY 1"
        ).fetchall()
        for year, count in per_year:
            facts.append((f"population_rows_year_{year}", count))
        facts.append(("first_date_in_file", str(min_date)))
        facts.append(("last_date_in_file", str(max_date)))
        facts.append(("complete_years_in_final_plan", f"{start_year}-{end_year}"))
        facts.append(("rows_with_missing_crash_date_file_wide_not_yearable", no_date))
        facts.append(("rows_on_default_crash_date_1900_or_1970_file_wide", default_dates))
        facts.append(("partial_first_year_by_observed_bounds", min_date.year if first_partial else "none"))
        facts.append(("partial_last_year_by_observed_bounds", max_date.year if last_partial else "none"))
        facts.append(("partial_year_rows_excluded_from_plan", con.execute(
            f"SELECT count(*) FROM crashes WHERE (crash_date < DATE '{start_year}-01-01' OR crash_date >= DATE '{end_year + 1}-01-01')"
            + (f" AND ({predicate})" if plan_id == 1 else "")
        ).fetchone()[0]))
        for col in TYPE_COLS:
            quoted_col = f'"{col}"'
            norm = f"upper(trim(coalesce({quoted_col}, '')))"
            nullish = f"({quoted_col} IS NULL OR {norm} IN ({quoted(UNKNOWN)}))"
            defaults = f"{norm} IN ({quoted(DEFAULT)})"
            missing_n, default_n = con.execute(
                f"SELECT count(*) FILTER (WHERE {nullish}), count(*) FILTER (WHERE {defaults}) "
                f"FROM crashes WHERE {scope}"
            ).fetchone()
            facts.append((f"{col}_missing_or_unknown_rows", missing_n))
            facts.append((f"{col}_default_label_rows", default_n))
            facts.append((f"{col}_impossible_value_assessment", "not independently testable: supplied schema has no allowed-code reference list"))
        nullish_exprs = [
            f'("{col}" IS NULL OR upper(trim(coalesce("{col}", \'\'))) IN ({quoted(UNKNOWN)}))'
            for col in TYPE_COLS
        ]
        default_exprs = [
            f'upper(trim(coalesce("{col}", \'\'))) IN ({quoted(DEFAULT)})'
            for col in TYPE_COLS
        ]
        all_nullish, any_default = con.execute(
            f"SELECT count(*) FILTER (WHERE {' AND '.join(nullish_exprs)}), "
            f"count(*) FILTER (WHERE {' OR '.join(default_exprs)}) FROM crashes WHERE {scope}"
        ).fetchone()
        facts.append(("rows_with_all_five_vehicle_type_fields_missing_or_unknown", all_nullish))
        facts.append(("rows_with_any_vehicle_type_default_label", any_default))
        facts_by_plan[plan_id] = facts
        with (ROOT / "out" / f"check_{plan_id}.csv").open("w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(("fact", "value"))
            writer.writerows(facts)
    con.close()


if __name__ == "__main__":
    main()
