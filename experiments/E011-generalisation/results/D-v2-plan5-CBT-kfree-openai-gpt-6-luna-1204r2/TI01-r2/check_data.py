import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
FILE = str(ROOT / "data" / "crashes.parquet")
VEHICLE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
OUTCOME_COLS = ["number_of_persons_injured", "number_of_persons_killed"]
YEARS = list(range(2013, 2026))
TAXI_VALUES = ["TAXI"]
CAR_VALUES = [
    "SEDAN",
    "STATION WAGON/SPORT UTILITY VEHICLE",
    "PASSENGER VEHICLE",
    "SPORT UTILITY / STATION WAGON",
    "4 DR SEDAN",
    "2 DR SEDAN",
    "CONVERTIBLE",
    "3-DOOR",
]


def qident(value):
    return '"' + value.replace('"', '""') + '"'


def is_missing_expr(column):
    v = f"upper(trim(cast({qident(column)} AS VARCHAR)))"
    return (
        f"({qident(column)} IS NULL OR {v} = '' OR "
        f"regexp_matches({v}, '^(UNKNOWN|UNK|N/?A|NONE|NULL|NOT KNOWN|UNSPECIFIED)(\\b.*)?$'))"
    )


def any_value(values):
    tests = []
    for col in VEHICLE_COLS:
        val = f"upper(trim(cast({qident(col)} AS VARCHAR)))"
        tests.append(f"{val} IN ({', '.join(repr(x) for x in values)})")
    return "(" + " OR ".join(tests) + ")"


def add(facts, fact, value):
    facts.append((fact, value))


def main():
    con = duckdb.connect()
    con.execute("SET threads=4")
    base = "read_parquet(?)"
    date_filter = "year(crash_date) BETWEEN 2013 AND 2025"
    facts_by_id = {1: [], 2: []}

    coverage = con.execute(
        f"SELECT year(crash_date), count(*), min(crash_date), max(crash_date) "
        f"FROM {base} WHERE {date_filter} GROUP BY 1 ORDER BY 1",
        [FILE],
    ).fetchall()
    null_dates = con.execute(
        f"SELECT count(*) FROM {base} WHERE crash_date IS NULL", [FILE]
    ).fetchone()[0]
    for year, count, first_date, last_date in coverage:
        for facts in facts_by_id.values():
            add(facts, f"rows_in_year.{year}", count)
            add(facts, f"date_coverage.{year}", f"{first_date} to {last_date}")
            add(facts, f"missing_rows.crash_date.in_scope.{year}", 0)
    for facts in facts_by_id.values():
        add(facts, "missing_rows.crash_date.all_file", null_dates)

    group_exprs = {"taxi-coded": any_value(TAXI_VALUES), "passenger-car-coded": any_value(CAR_VALUES)}
    for group, expression in group_exprs.items():
        rows = con.execute(
            f"SELECT year(crash_date), count(*) FROM {base} "
            f"WHERE {date_filter} AND {expression} GROUP BY 1 ORDER BY 1",
            [FILE],
        ).fetchall()
        counts = dict(rows)
        for facts in facts_by_id.values():
            for year in YEARS:
                add(facts, f"population_rows.{group}.{year}", counts.get(year, 0))
    all_group_rows = con.execute(
        f"SELECT year(crash_date), count(*) FROM {base} WHERE {date_filter} AND "
        f"({group_exprs['taxi-coded']} OR {group_exprs['passenger-car-coded']}) "
        f"GROUP BY 1 ORDER BY 1",
        [FILE],
    ).fetchall()
    all_group_counts = dict(all_group_rows)
    for facts in facts_by_id.values():
        for year in YEARS:
            add(facts, f"population_rows.either_group.{year}", all_group_counts.get(year, 0))

    selected_values = sorted(set(TAXI_VALUES + CAR_VALUES))
    for col in VEHICLE_COLS:
        for facts in facts_by_id.values():
            add(facts, f"default_value_review.{col}", "No schema-defined default; OTHER is a category and is not imputed as taxi or passenger car")
            add(facts, f"impossible_value_review.{col}", "Free-text VARCHAR labels have no defined valid-value list; unrecognized values remain unmatched")
        missing_expr = is_missing_expr(col)
        rows = con.execute(
            f"SELECT year(crash_date), count(*) AS n, "
            f"count(*) FILTER (WHERE {missing_expr}) AS missing_n "
            f"FROM {base} WHERE {date_filter} GROUP BY 1 ORDER BY 1",
            [FILE],
        ).fetchall()
        for year, n, missing_n in rows:
            for facts in facts_by_id.values():
                add(facts, f"missing_rows.{col}.{year}", missing_n)
                add(facts, f"missing_share.{col}.{year}", round(missing_n / n, 6) if n else None)

        for group, expression in group_exprs.items():
            rows = con.execute(
                f"SELECT year(crash_date), count(*) AS n, "
                f"count(*) FILTER (WHERE {missing_expr}) AS missing_n "
                f"FROM {base} WHERE {date_filter} AND {expression} "
                f"GROUP BY 1 ORDER BY 1",
                [FILE],
            ).fetchall()
            for year, n, missing_n in rows:
                for facts in facts_by_id.values():
                    add(facts, f"missing_rows.{col}.{group}.{year}", missing_n)
                    add(facts, f"missing_share.{col}.{group}.{year}", round(missing_n / n, 6) if n else None)

        for selected in selected_values:
            rows = con.execute(
                f"SELECT year(crash_date), count(*) FILTER (WHERE "
                f"upper(trim(cast({qident(col)} AS VARCHAR))) = ?) "
                f"FROM {base} WHERE {date_filter} GROUP BY 1 ORDER BY 1",
                [selected, FILE],
            ).fetchall()
            for year, count in rows:
                for facts in facts_by_id.values():
                    add(facts, f"selected_code_rows.{col}.{selected}.{year}", count)

        other_rows = con.execute(
            f"SELECT year(crash_date), count(*) FILTER (WHERE "
            f"upper(trim(cast({qident(col)} AS VARCHAR))) = 'OTHER') "
            f"FROM {base} WHERE {date_filter} GROUP BY 1 ORDER BY 1",
            [FILE],
        ).fetchall()
        for year, count in other_rows:
            for facts in facts_by_id.values():
                add(facts, f"default_candidate_rows.{col}.OTHER.{year}", count)

        for group, expression in group_exprs.items():
            for selected in selected_values:
                rows = con.execute(
                    f"SELECT year(crash_date), count(*) FILTER (WHERE "
                    f"upper(trim(cast({qident(col)} AS VARCHAR))) = ?) "
                    f"FROM {base} WHERE {date_filter} AND {expression} "
                    f"GROUP BY 1 ORDER BY 1",
                    [selected, FILE],
                ).fetchall()
                for year, count in rows:
                    for facts in facts_by_id.values():
                        add(facts, f"population_code_rows.{group}.{col}.{selected}.{year}", count)

        for group, values in (("taxi-coded", TAXI_VALUES), ("passenger-car-coded", CAR_VALUES)):
            for selected in values:
                rows = con.execute(
                    f"SELECT year(crash_date), count(*) FILTER (WHERE "
                    f"upper(trim(cast({qident(col)} AS VARCHAR))) = ?) "
                    f"FROM {base} WHERE {date_filter} GROUP BY 1 ORDER BY 1",
                    [selected, FILE],
                ).fetchall()
                for year, count in rows:
                    for facts in facts_by_id.values():
                        add(facts, f"group_value_rows.{group}.{col}.{selected}.{year}", count)

    for outcome_col in OUTCOME_COLS:
        missing_expr = f"{qident(outcome_col)} IS NULL"
        for group, expression in group_exprs.items():
            rows = con.execute(
                f"SELECT year(crash_date), count(*) FILTER (WHERE {missing_expr}) "
                f"FROM {base} WHERE {date_filter} AND {expression} GROUP BY 1 ORDER BY 1",
                [FILE],
            ).fetchall()
            counts = dict(rows)
            for facts in facts_by_id.values():
                for year in YEARS:
                    add(facts, f"missing_rows.{outcome_col}.{group}.{year}", counts.get(year, 0))

    any_outcome_missing = "(" + " OR ".join(f"{qident(col)} IS NULL" for col in OUTCOME_COLS) + ")"
    for group, expression in group_exprs.items():
        rows = con.execute(
            f"SELECT year(crash_date), count(*) FILTER (WHERE {any_outcome_missing}) "
            f"FROM {base} WHERE {date_filter} AND {expression} GROUP BY 1 ORDER BY 1",
            [FILE],
        ).fetchall()
        counts = dict(rows)
        for facts in facts_by_id.values():
            for year in YEARS:
                add(facts, f"rows_dropped_missing_outcome.{group}.{year}", counts.get(year, 0))

    for option_id, facts in facts_by_id.items():
        path = OUT / f"check_{option_id}.csv"
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            writer.writerow(["fact", "value"])
            writer.writerows(facts)
    con.close()


if __name__ == "__main__":
    main()
