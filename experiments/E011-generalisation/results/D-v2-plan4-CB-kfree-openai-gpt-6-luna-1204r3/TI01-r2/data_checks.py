from pathlib import Path

import duckdb
import pandas as pd


con = duckdb.connect()
con.execute(
    "CREATE VIEW crashes AS SELECT * FROM read_parquet('data/crashes.parquet')"
)
base = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
slots = [f"vehicle_type_code{i}" for i in range(1, 6)]
unknown_tokens = [
    "",
    "unknown",
    "unspecified",
    "not specified",
    "not provided",
    "n/a",
    "na",
    "unk",
    "null",
    "none",
    "other",
    "-",
    "not entered",
]
token_sql = ", ".join("'" + token + "'" for token in unknown_tokens)
car_codes = [
    "PASSENGER VEHICLE",
    "SEDAN",
    "2 DR SEDAN",
    "4 DR SEDAN",
    "CONVERTIBLE",
    "SPORT UTILITY / STATION WAGON",
    "STATION WAGON/SPORT UTILITY VEHICLE",
]
car_code_sql = ", ".join("'" + code + "'" for code in car_codes)
groups = {
    "TAXI": " OR ".join(
        f"upper(trim(coalesce({column}, ''))) = 'TAXI'" for column in slots
    ),
    "passenger-car body-type proxy": " OR ".join(
        f"upper(trim(coalesce({column}, ''))) IN ({car_code_sql})"
        for column in slots
    ),
}
population = "(" + " OR ".join(f"({expr})" for expr in groups.values()) + ")"
complete_outcomes = (
    "number_of_persons_injured IS NOT NULL "
    "AND number_of_persons_killed IS NOT NULL"
)


def run_check(plan_id):
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    population_count = con.execute(
        f"SELECT count(*) FROM crashes WHERE {base} AND {population}"
    ).fetchone()[0]
    add("population rows, 2013-2025 (union of matching code involvement)", population_count)
    candidate_count = con.execute(
        f"SELECT count(*) FROM crashes WHERE {base}"
    ).fetchone()[0]
    add("all NYC crash rows in 2013-2025 before vehicle-type filter", candidate_count)
    missing_dates = con.execute(
        f"SELECT count(*) FROM crashes WHERE {base} AND crash_date IS NULL"
    ).fetchone()[0]
    add("crash_date missing rows among 2013-2025 date-filter candidates", missing_dates)
    add("rows excluded for lacking a selected vehicle-type code, 2013-2025", candidate_count - population_count)

    yearly_population = dict(
        con.execute(
            f"SELECT year(crash_date), count(*) FROM crashes WHERE {base} AND {population} GROUP BY 1"
        ).fetchall()
    )
    for year in range(2013, 2026):
        add(f"population rows in {year}", yearly_population.get(year, 0))
    complete_population_count = con.execute(
        f"SELECT count(*) FROM crashes WHERE {base} AND {population} AND {complete_outcomes}"
    ).fetchone()[0]
    add("population rows with both outcome fields present, 2013-2025", complete_population_count)
    complete_population_yearly = dict(
        con.execute(
            f"SELECT year(crash_date), count(*) FROM crashes WHERE {base} "
            f"AND {population} AND {complete_outcomes} GROUP BY 1"
        ).fetchall()
    )
    for year in range(2013, 2026):
        add(
            f"population rows with both outcome fields present in {year}",
            complete_population_yearly.get(year, 0),
        )
    candidate_yearly = dict(
        con.execute(
            f"SELECT year(crash_date), count(*) FROM crashes WHERE {base} GROUP BY 1"
        ).fetchall()
    )
    for year in range(2013, 2026):
        add(f"all NYC crash rows before vehicle-type filter in {year}", candidate_yearly.get(year, 0))

    for label, expression in groups.items():
        count = con.execute(
            f"SELECT count(*) FROM crashes WHERE {base} AND ({expression})"
        ).fetchone()[0]
        add(f"rows involving {label} code, 2013-2025", count)
        yearly = dict(
            con.execute(
                f"SELECT year(crash_date), count(*) FROM crashes WHERE {base} AND ({expression}) GROUP BY 1"
            ).fetchall()
        )
        for year in range(2013, 2026):
            add(f"rows involving {label} code in {year}", yearly.get(year, 0))
        complete_count = con.execute(
            f"SELECT count(*) FROM crashes WHERE {base} AND ({expression}) AND {complete_outcomes}"
        ).fetchone()[0]
        add(f"rows involving {label} code with complete outcome fields, 2013-2025", complete_count)
        yearly_complete = dict(
            con.execute(
                f"SELECT year(crash_date), count(*) FROM crashes WHERE {base} "
                f"AND ({expression}) AND {complete_outcomes} GROUP BY 1"
            ).fetchall()
        )
        for year in range(2013, 2026):
            add(
                f"rows involving {label} code with complete outcome fields in {year}",
                yearly_complete.get(year, 0),
            )

    original_car_expression = " OR ".join(
        f"upper(trim(coalesce({column}, ''))) = 'PASSENGER VEHICLE'"
        for column in slots
    )
    original_car_yearly = dict(
        con.execute(
            f"SELECT year(crash_date), count(*) FROM crashes WHERE {base} "
            f"AND ({original_car_expression}) GROUP BY 1"
        ).fetchall()
    )
    for year in range(2013, 2026):
        add(
            f"rows with original exact PASSENGER VEHICLE code in {year} (taxonomy check)",
            original_car_yearly.get(year, 0),
        )

    coverage = con.execute(
        f"SELECT year(crash_date), min(crash_date), max(crash_date), count(*) "
        f"FROM crashes WHERE {base} GROUP BY 1 ORDER BY 1"
    ).fetchall()
    for year, first_date, last_date, count in coverage:
        add(
            f"all crash rows in year {year} date coverage (min to max; row count)",
            f"{first_date} to {last_date}; {count}",
        )

    # Inspect only planned vehicle-type columns and years to decide whether
    # the literal code labels remain comparable across the full period.
    code_cells = " UNION ALL ".join(
        f"SELECT year(crash_date) AS yr, upper(trim({column})) AS code "
        f"FROM crashes WHERE {base} AND {column} IS NOT NULL AND trim({column}) <> ''"
        for column in slots
    )
    for label, condition in (
        ("2013-2016", "yr BETWEEN 2013 AND 2016"),
        ("2017-2025", "yr BETWEEN 2017 AND 2025"),
    ):
        values = con.execute(
            f"SELECT code, count(*) FROM ({code_cells}) WHERE {condition} "
            "GROUP BY 1 ORDER BY 2 DESC LIMIT 30"
        ).fetchall()
        add(
            f"most frequent nonblank vehicle type code cells, {label} (top 30)",
            "; ".join(f"{code}={count}" for code, count in values),
        )

    for column in slots:
        missing = (
            f"{column} IS NULL OR "
            f"lower(trim(coalesce({column}, ''))) IN ({token_sql})"
        )
        all_year_rows = con.execute(
            f"SELECT count(*) FROM crashes WHERE {base} AND ({missing})"
        ).fetchone()[0]
        add(
            f"{column} missing/unknown/default-placeholder rows on all 2013-2025 rows before vehicle filter",
            all_year_rows,
        )
        population_rows = con.execute(
            f"SELECT count(*) FROM crashes WHERE {base} AND {population} AND ({missing})"
        ).fetchone()[0]
        add(
            f"{column} missing/unknown/default-placeholder rows within selected population",
            population_rows,
        )
        defaults = con.execute(
            f"SELECT coalesce(nullif(trim({column}), ''), '<NULL/blank>'), count(*) "
            f"FROM crashes WHERE {base} AND "
            f"lower(trim(coalesce({column}, ''))) IN ({token_sql}) "
            f"GROUP BY 1 ORDER BY 2 DESC"
        ).fetchall()
        add(
            f"{column} placeholder/default breakdown on 2013-2025 rows",
            "; ".join(f"{value}={count}" for value, count in defaults)
            if defaults
            else "none found",
        )
        add(
            f"{column} impossible-value check",
            "not classifiable: source description provides no allowed-value dictionary for free-text vehicle codes",
        )

    for column in ("number_of_persons_injured", "number_of_persons_killed"):
        missing_count = con.execute(
            f"SELECT count(*) FROM crashes WHERE {base} AND {population} AND {column} IS NULL"
        ).fetchone()[0]
        add(f"{column} missing rows in selected population (missing count only)", missing_count)
    either_missing = con.execute(
        f"SELECT count(*) FROM crashes WHERE {base} AND {population} "
        "AND (number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL)"
    ).fetchone()[0]
    add(
        "rows missing either persons-injured or persons-killed field in selected population (missing count only)",
        either_missing,
    )

    pd.DataFrame(facts).to_csv(Path("out") / f"check_{plan_id}.csv", index=False)
    print(f"check_{plan_id}: {len(facts)} facts; population rows={population_count}")


run_check(1)
run_check(2)
