import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN_TOKENS = {
    "", "UNKNOWN", "UNKN", "UNSPECIFIED", "NOT REPORTED", "NOT PROVIDED",
    "N/A", "NA", "NONE", "NULL", "OTHER", ".", "..",
}
UNUSABLE_ONLY_TOKENS = UNKNOWN_TOKENS - {"OTHER"}


def quote_identifier(name):
    return '"' + name.replace('"', '""') + '"'


def main():
    con = duckdb.connect()
    con.execute("SET threads=4")
    source = "read_parquet(?)"
    params = [str(DATA)]
    token_placeholders = ", ".join("?" for _ in UNKNOWN_TOKENS)
    date_expr = "CAST(crash_date AS DATE)"
    final_filter = f"{date_expr} BETWEEN DATE '2013-01-01' AND DATE '2025-12-31'"
    rows = []

    def add(fact, value):
        rows.append((fact, str(value)))

    total, dated, first_date, last_date = con.execute(
        f"SELECT count(*), count({date_expr}), min({date_expr}), max({date_expr}) FROM {source}", params
    ).fetchone()
    add("population.rows_with_usable_crash_date", dated)
    add("population.rows_without_usable_crash_date_excluded_from_all_years", total - dated)
    add("coverage.first_crash_date", first_date)
    add("coverage.last_crash_date", last_date)

    yearly = con.execute(
        f"SELECT year({date_expr}) AS yr, count(*) AS n, min({date_expr}), max({date_expr}) "
        f"FROM {source} WHERE {date_expr} IS NOT NULL GROUP BY yr ORDER BY yr", params
    ).fetchall()
    for yr, count, first, last in yearly:
        add(f"population.rows.year.{yr}", count)
        add(f"coverage.year.{yr}.first_date", first)
        add(f"coverage.year.{yr}.last_date", last)
        complete = first.month == 1 and first.day == 1 and last.month == 12 and last.day == 31
        add(f"coverage.year.{yr}.calendar_year_complete_by_observed_date_range", complete)

    final_rows = con.execute(
        f"SELECT count(*) FROM {source} WHERE {final_filter}", params
    ).fetchone()[0]
    add("final_population.rows.2013_through_2025", final_rows)

    # The vehicle columns form the grouping variable. Count NULL, blank and
    # common unknown/default codes on the full dated population, before grouping.
    # Audit missing/default rates and only the selected emergency-code values;
    # ordinary vehicle-category frequencies are not relevant to this grouping.
    for col in VEHICLE_COLUMNS:
        qcol = quote_identifier(col)
        result = con.execute(
            f"SELECT count(*) AS n, "
            f"count(*) FILTER (WHERE {qcol} IS NULL OR upper(trim(CAST({qcol} AS VARCHAR))) IN ({token_placeholders})) AS missing_default "
            f"FROM {source} WHERE {final_filter}",
            sorted(UNKNOWN_TOKENS) + params,
        ).fetchone()
        add(f"column.{col}.rows_missing_or_default", result[1])
        add(f"column.{col}.rows_population", result[0])
        values = con.execute(
            f"SELECT CAST({qcol} AS VARCHAR) AS value, count(*) AS n FROM {source} "
            f"WHERE {final_filter} GROUP BY value ORDER BY n DESC, value",
            params,
        ).fetchall()
        for value, n in values:
            if value is not None:
                norm = " ".join(value.upper().split())
                if any(token in norm for token in ("AMB", "FIRE", "FDNY")):
                    add(f"column.{col}.selected_emergency_code_value.{value}", n)
                if norm in UNKNOWN_TOKENS:
                    add(f"column.{col}.default_value.{value}", n)
        by_year = con.execute(
            f"SELECT year({date_expr}) AS yr, count(*) FILTER (WHERE {qcol} IS NULL OR "
            f"upper(trim(CAST({qcol} AS VARCHAR))) IN ({token_placeholders})) AS missing_default, "
            f"count(*) FILTER (WHERE regexp_matches(upper(coalesce(CAST({qcol} AS VARCHAR), '')), 'AMB|FIRE|FDNY')) AS emergency_code "
            f"FROM {source} WHERE {final_filter} GROUP BY yr ORDER BY yr",
            sorted(UNKNOWN_TOKENS) + params,
        ).fetchall()
        for yr, missing, selected in by_year:
            add(f"column.{col}.year.{yr}.rows_missing_or_default", missing)
            year_count = dict((y, n) for y, n, _, _ in yearly)[yr]
            add(f"column.{col}.year.{yr}.share_missing_or_default", round(missing / year_count, 6))
            add(f"column.{col}.year.{yr}.rows_with_selected_emergency_code", selected)

    usable_tests = [
        f"({quote_identifier(c)} IS NOT NULL AND upper(trim(CAST({quote_identifier(c)} AS VARCHAR))) NOT IN "
        f"({', '.join(repr(x) for x in sorted(UNUSABLE_ONLY_TOKENS))}))"
        for c in VEHICLE_COLUMNS
    ]
    emergency_tests = [
        f"regexp_matches(upper(coalesce(CAST({quote_identifier(c)} AS VARCHAR), '')), 'AMB|FIRE|FDNY')"
        for c in VEHICLE_COLUMNS
    ]
    any_usable = " OR ".join(usable_tests)
    any_emergency = " OR ".join(emergency_tests)
    group_counts = con.execute(
        f"SELECT count(*) FILTER (WHERE {any_emergency}), "
        f"count(*) FILTER (WHERE NOT ({any_emergency}) AND ({any_usable})), "
        f"count(*) FILTER (WHERE NOT ({any_usable})) FROM {source} WHERE {final_filter}",
        params,
    ).fetchone()
    add("group_rows.ambulance_or_fire_department_vehicle_code_matched", group_counts[0])
    add("group_rows.no_emergency_code_and_at_least_one_usable_vehicle_code", group_counts[1])
    add("group_rows.no_usable_vehicle_codes_unclassifiable", group_counts[2])

    yearly_groups = con.execute(
        f"SELECT year({date_expr}) AS yr, "
        f"count(*) FILTER (WHERE {any_emergency}), "
        f"count(*) FILTER (WHERE NOT ({any_emergency}) AND ({any_usable})), "
        f"count(*) FILTER (WHERE NOT ({any_usable})) "
        f"FROM {source} WHERE {final_filter} GROUP BY yr ORDER BY yr",
        params,
    ).fetchall()
    for yr, emergency_n, other_n, unclassified_n in yearly_groups:
        add(f"group_rows.year.{yr}.ambulance_or_fire_department_vehicle_code_matched", emergency_n)
        add(f"group_rows.year.{yr}.no_emergency_code_and_usable_vehicle_code", other_n)
        add(f"group_rows.year.{yr}.no_usable_vehicle_codes_unclassifiable", unclassified_n)

    # The injury metric uses this outcome column. As required, inspect only its
    # missingness, never its values, in the check stage.
    outcome_missing = con.execute(
        f"SELECT count(*) FILTER (WHERE number_of_persons_injured IS NULL) FROM {source} "
        f"WHERE {final_filter}", params
    ).fetchone()[0]
    add("column.number_of_persons_injured.rows_missing", outcome_missing)

    with (OUT / "check_1.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(rows)
    with (OUT / "check_2.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(rows)


if __name__ == "__main__":
    main()
