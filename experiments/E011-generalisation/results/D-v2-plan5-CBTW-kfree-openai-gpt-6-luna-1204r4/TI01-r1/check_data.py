import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
VEHICLE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
YEARS = list(range(2013, 2026))
MISSING = "(lower(trim(coalesce({col}, ''))) IN ('', 'unknown', 'unspecified', 'not known', 'n/a', 'na', 'null', 'none', '-'))"
TAXI_LABELS = ["TAXI"]
CAR_LABELS = [
    "PASSENGER VEHICLE",
    "SEDAN",
    "2 DR SEDAN",
    "4 DR SEDAN",
    "SPORT UTILITY / STATION WAGON",
    "STATION WAGON/SPORT UTILITY VEHICLE",
]


def rows(conn, sql):
    return conn.execute(sql).fetchall()


def main():
    conn = duckdb.connect()
    conn.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{DATA.as_posix()}')")
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    year_filter = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
    taxi_values = ", ".join("'" + v.replace("'", "''") + "'" for v in TAXI_LABELS)
    car_values = ", ".join("'" + v.replace("'", "''") + "'" for v in CAR_LABELS)
    is_taxi = " OR ".join(f"upper(trim(coalesce({c}, ''))) IN ({taxi_values})" for c in VEHICLE_COLS)
    is_car = " OR ".join(f"upper(trim(coalesce({c}, ''))) IN ({car_values})" for c in VEHICLE_COLS)
    population = f"({is_taxi}) OR ({is_car})"
    group_case = f"CASE WHEN ({is_taxi}) AND ({is_car}) THEN 'both' WHEN ({is_taxi}) THEN 'taxi only' ELSE 'passenger-vehicle only' END"

    # Coverage and row counts; no outcome values are computed here.
    coverage = rows(conn, "SELECT min(crash_date), max(crash_date), count(*) FROM crashes")
    add("file_coverage_min_date", coverage[0][0])
    add("file_coverage_max_date", coverage[0][1])
    add("file_total_rows", coverage[0][2])
    annual = rows(conn, f"""
        SELECT year(crash_date) AS yr, count(*) AS all_rows,
               min(crash_date) AS first_date, max(crash_date) AS last_date,
               count(*) FILTER (WHERE {population}) AS population_rows
        FROM crashes WHERE {year_filter} GROUP BY yr ORDER BY yr
    """)
    for yr, count, first, last, pop_count in annual:
        add(f"year_{yr}_all_crash_rows", count)
        add(f"year_{yr}_population_rows_before_outcome_checks", pop_count)
        add(f"year_{yr}_first_crash_date", first)
        add(f"year_{yr}_last_crash_date", last)
        add(f"year_{yr}_coverage_partial", first is not None and (str(first)[:10] != f"{yr}-01-01" or str(last)[:10] != f"{yr}-12-31"))
    pop_totals = rows(conn, f"SELECT count(*) FROM crashes WHERE {year_filter} AND ({population})")[0][0]
    all_rows_in_years = rows(conn, f"SELECT count(*) FROM crashes WHERE {year_filter}")[0][0]
    add("population_rows_2013_2025_before_outcome_checks", pop_totals)
    add("all_crash_rows_2013_2025", all_rows_in_years)
    add("rows_without_any_selected_taxi_or_car_type_label_2013_2025", all_rows_in_years - pop_totals)
    add("share_without_any_selected_taxi_or_car_type_label_2013_2025", f"{(all_rows_in_years - pop_totals) / all_rows_in_years:.6%}")
    grouped = rows(conn, f"""
        SELECT year(crash_date), {group_case} AS grp, count(*)
        FROM crashes WHERE {year_filter} AND ({population})
        GROUP BY 1, 2 ORDER BY 1, 2
    """)
    for yr, grp, count in grouped:
        add(f"year_{yr}_population_group_rows_{grp.replace(' ', '_')}", count)

    # Vehicle columns are checked before their membership filter on all rows in each year,
    # and on population rows for their selected group values.
    for col in VEHICLE_COLS:
        miss = MISSING.format(col=col)
        total = rows(conn, f"SELECT count(*), count(*) FILTER (WHERE {miss}) FROM crashes WHERE {year_filter}")[0]
        add(f"{col}_missing_or_unknown_rows_all_2013_2025_before_filter", f"{total[1]} / {total[0]}")
        ptotal = rows(conn, f"SELECT count(*), count(*) FILTER (WHERE {miss}) FROM crashes WHERE {year_filter} AND ({population})")[0]
        add(f"{col}_missing_or_unknown_rows_in_population", f"{ptotal[1]} / {ptotal[0]}")
        by_year = rows(conn, f"""
            SELECT year(crash_date), count(*), count(*) FILTER (WHERE {miss})
            FROM crashes WHERE {year_filter} GROUP BY 1 ORDER BY 1
        """)
        for yr, n, nmiss in by_year:
            add(f"year_{yr}_{col}_missing_or_unknown_share_before_filter", f"{nmiss}/{n} ({(nmiss/n if n else 0):.6%})")
        population_by_year = rows(conn, f"""
            SELECT year(crash_date), count(*), count(*) FILTER (WHERE {miss})
            FROM crashes WHERE {year_filter} AND ({population}) GROUP BY 1 ORDER BY 1
        """)
        for yr, n, nmiss in population_by_year:
            add(f"year_{yr}_{col}_missing_or_unknown_share_in_population", f"{nmiss}/{n} ({(nmiss/n if n else 0):.6%})")
        for token in TAXI_LABELS + CAR_LABELS:
            selected = rows(conn, f"""
                SELECT count(*) FILTER (WHERE upper(trim(coalesce({col}, ''))) = '{token}')
                FROM crashes WHERE {year_filter} AND ({population})
            """)[0][0]
            token_key = token.lower().replace(" ", "_").replace("/", "_")
            add(f"{col}_population_rows_value_{token_key}", selected)
            selected_all_by_year = rows(conn, f"""
                SELECT year(crash_date), count(*) FILTER (WHERE upper(trim(coalesce({col}, ''))) = '{token}')
                FROM crashes WHERE {year_filter} GROUP BY 1 ORDER BY 1
            """)
            for yr, count in selected_all_by_year:
                add(f"year_{yr}_{col}_all_rows_value_{token_key}", count)
            selected_by_year = rows(conn, f"""
                SELECT year(crash_date), count(*) FILTER (WHERE upper(trim(coalesce({col}, ''))) = '{token}')
                FROM crashes WHERE {year_filter} AND ({population}) GROUP BY 1 ORDER BY 1
            """)
            for yr, count in selected_by_year:
                add(f"year_{yr}_{col}_population_value_{token_key}_rows", count)
        value_counts = rows(conn, f"""
            SELECT year(crash_date), coalesce(nullif(trim({col}), ''), '(missing)'), count(*)
            FROM crashes WHERE {year_filter}
            GROUP BY 1, 2 ORDER BY 1, 3 DESC, 2
        """)
        for yr, value, count in value_counts:
            add(f"year_{yr}_{col}_all_rows_value_count_{value}", count)

    # Each outcome column is inspected only for missingness, never for values or sums.
    outcome_cols = {
        1: ["number_of_persons_injured", "number_of_persons_killed"],
        2: ["number_of_persons_killed"],
    }
    common_facts = list(facts)
    plan_facts = {}
    for plan_id, columns in outcome_cols.items():
        facts = []
        for col in columns:
            total = rows(conn, f"SELECT count(*), count(*) FILTER (WHERE {col} IS NULL) FROM crashes WHERE {year_filter} AND ({population})")[0]
            add(f"plan_{plan_id}_{col}_missing_rows_in_population", f"{total[1]} / {total[0]}")
        plan_facts[plan_id] = common_facts + facts

    for plan_id in (1, 2):
        path = OUT / f"check_{plan_id}.csv"
        with path.open("w", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=["fact", "value"])
            writer.writeheader()
            writer.writerows(plan_facts[plan_id])

    print(json.dumps({"facts_written_per_plan": len(plan_facts[1]), "population_rows": pop_totals, "annual": annual}, default=str, indent=2))


if __name__ == "__main__":
    main()
