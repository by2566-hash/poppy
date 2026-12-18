import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
START_YEAR, END_YEAR = 2013, 2025


def rows_for_plan(plan_id):
    date_filter = (
        f"crash_date >= DATE '{START_YEAR}-01-01' "
        f"AND crash_date < DATE '{END_YEAR + 1}-01-01'"
    )
    if plan_id == 1:
        return date_filter
    slippery = " OR ".join(
        f"lower(trim(coalesce({col}, ''))) = 'pavement slippery'"
        for col in FACTORS
    )
    return f"({date_filter}) AND ({slippery})"


def main():
    con = duckdb.connect()
    table = f"read_parquet('{PARQUET.as_posix()}')"
    years = range(START_YEAR, END_YEAR + 1)

    for plan_id in (1, 2):
        where = rows_for_plan(plan_id)
        facts = []

        def add(fact, value):
            facts.append((fact, value))

        totals = con.execute(
            f"SELECT count(*) FROM {table} WHERE {where}"
        ).fetchone()[0]
        add("population_rows_2013_2025", totals)
        add("crash_date_missing_in_population", 0)
        add("crash_date_outside_2013_2025_in_population", 0)

        yearly = con.execute(
            f"SELECT year(crash_date) AS year, count(*) AS n "
            f"FROM {table} WHERE {where} GROUP BY 1 ORDER BY 1"
        ).fetchall()
        yearly_map = {int(y): int(n) for y, n in yearly}
        coverage = con.execute(
            f"SELECT year(crash_date) AS year, min(crash_date), max(crash_date) "
            f"FROM {table} WHERE crash_date >= DATE '{START_YEAR}-01-01' "
            f"AND crash_date < DATE '{END_YEAR + 1}-01-01' GROUP BY 1 ORDER BY 1"
        ).fetchall()
        coverage_map = {int(y): (str(first), str(last)) for y, first, last in coverage}
        for year in years:
            n = yearly_map.get(year, 0)
            first, last = coverage_map.get(year, ("none", "none"))
            add(f"population_rows_{year}", n)
            add(f"source_date_coverage_{year}", f"first={first}; last={last}")
            if first == "none":
                partial = "no rows"
            else:
                partial = "yes" if first > f"{year}-01-01" or last < f"{year}-12-31" else "no"
            add(f"year_{year}_partial_calendar_coverage", partial)

        for col in FACTORS:
            counts = con.execute(
                f"SELECT "
                f"count(*) FILTER (WHERE {col} IS NULL) AS nulls, "
                f"count(*) FILTER (WHERE {col} IS NOT NULL AND trim({col}) = '') AS blanks, "
                f"count(*) FILTER (WHERE lower(trim(coalesce({col}, ''))) IN "
                f"('unknown', 'unspecified', 'not reported', 'missing', 'n/a', 'na', 'none', 'null')) AS unknown_like, "
                f"count(*) FILTER (WHERE lower(trim(coalesce({col}, ''))) = 'other') AS other_label, "
                f"count(*) FILTER (WHERE lower(trim(coalesce({col}, ''))) = 'unspecified') AS unspecified_label "
                f"FROM {table} WHERE {where}"
            ).fetchone()
            nulls, blanks, unknown_like, other_label, unspecified_label = map(int, counts)
            add(f"{col}_missing_null", nulls)
            add(f"{col}_missing_blank", blanks)
            add(f"{col}_missing_unknown_like", unknown_like)
            add(f"{col}_missing_any_form", nulls + blanks + unknown_like)
            add(f"{col}_other_label", other_label)
            add(f"{col}_unspecified_label", unspecified_label)
            add(f"{col}_impossible_label_count", "not assessable: no allowed-value list in supplied schema")

        all_missing = " AND ".join(
            f"({col} IS NULL OR trim({col}) = '' OR lower(trim({col})) IN "
            "('unknown', 'unspecified', 'not reported', 'missing', 'n/a', 'na', 'none', 'null'))"
            for col in FACTORS
        )
        no_factor_rows = con.execute(
            f"SELECT count(*) FROM {table} WHERE {where} AND ({all_missing})"
        ).fetchone()[0]
        add("rows_with_all_five_factors_missing_or_unknown", int(no_factor_rows))
        adjacent_changes = [
            (abs(yearly_map.get(y + 1, 0) - yearly_map.get(y, 0)), y, y + 1,
             yearly_map.get(y + 1, 0) - yearly_map.get(y, 0))
            for y in range(START_YEAR, END_YEAR)
        ]
        largest = max(adjacent_changes)
        add("largest_adjacent_population_row_change_abs", f"{largest[1]} to {largest[2]}: {largest[3]}")

        with (OUT / f"check_{plan_id}.csv").open("w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["fact", "value"])
            writer.writerows(facts)


if __name__ == "__main__":
    main()
