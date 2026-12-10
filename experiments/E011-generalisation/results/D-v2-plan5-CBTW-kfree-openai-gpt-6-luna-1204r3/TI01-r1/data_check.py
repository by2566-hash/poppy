from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
PARQUET = ROOT / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
YEARS = list(range(2013, 2026))
SELECTED = ["TAXI", "PASSENGER VEHICLE"]
PRIVATE_CAR_CODES = [
    "PASSENGER VEHICLE",
    "SEDAN",
    "4 DR SEDAN",
    "2 DR SEDAN",
    "SPORT UTILITY / STATION WAGON",
    "STATION WAGON/SPORT UTILITY VEHICLE",
]
UNKNOWN_WORDS = ["UNKNOWN", "UNSPECIFIED", "N/A", "NA", "NONE", "NULL", "NOT REPORTED", "NOT KNOWN"]
DEFAULT_WORDS = ["OTHER", "UNKNOWN", "UNSPECIFIED", "N/A", "NA", "NONE", "NULL", "0"]

con = duckdb.connect()
parquet_sql_path = str(PARQUET).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{parquet_sql_path}')")
rows = []


def add(fact, value):
    rows.append({"fact": fact, "value": str(value)})


annual = con.execute(
    """SELECT year(crash_date) AS year, count(*) AS rows,
              min(crash_date) AS first_date, max(crash_date) AS last_date
       FROM crashes WHERE year(crash_date) BETWEEN 2013 AND 2025
       GROUP BY 1 ORDER BY 1"""
).df()
for year in YEARS:
    rec = annual[annual.year == year]
    if rec.empty:
        add(f"all_crashes_year_{year}", "rows=0; first_date=none; last_date=none")
    else:
        r = rec.iloc[0]
        add(f"all_crashes_year_{year}", f"rows={int(r['rows'])}; first_date={r['first_date']}; last_date={r['last_date']}")

for col in VEHICLE_COLUMNS:
    norm = f"upper(trim(coalesce(cast({col} AS VARCHAR), '')))"
    stats = con.execute(
        f"""SELECT count(*) AS n,
                   count(*) FILTER (WHERE {col} IS NULL OR trim(cast({col} AS VARCHAR)) = '') AS null_or_blank,
                   count(*) FILTER (WHERE {norm} IN ({','.join(repr(x) for x in UNKNOWN_WORDS)})) AS unknown_placeholder,
                   count(*) FILTER (WHERE {norm} IN ({','.join(repr(x) for x in DEFAULT_WORDS)})) AS default_code
            FROM crashes WHERE year(crash_date) BETWEEN 2013 AND 2025"""
    ).fetchone()
    add(f"{col}_all_rows_2013_2025_missing_or_blank", f"{stats[1]} of {stats[0]}")
    add(f"{col}_all_rows_2013_2025_unknown_placeholder", f"{stats[2]} of {stats[0]}")
    add(f"{col}_all_rows_2013_2025_default_codes", f"{stats[3]} of {stats[0]} (OTHER/UNKNOWN/UNSPECIFIED/N/A/NA/NONE/NULL/0)")
    for year in YEARS:
        year_n = con.execute(
            f"""SELECT count(*) AS n,
                       count(*) FILTER (WHERE {col} IS NULL OR trim(cast({col} AS VARCHAR)) = '') AS miss,
                       count(*) FILTER (WHERE {norm} IN ({','.join(repr(x) for x in UNKNOWN_WORDS)})) AS unknown_n,
                       count(*) FILTER (WHERE {norm} IN ({','.join(repr(x) for x in DEFAULT_WORDS)})) AS default_n,
                       count(*) FILTER (WHERE {norm} = 'TAXI') AS taxi_n,
                       count(*) FILTER (WHERE {norm} = 'PASSENGER VEHICLE') AS passenger_n
                FROM crashes WHERE year(crash_date) = ?""",
            [year],
        ).fetchone()
        n, miss, unknown_n, default_n, taxi_n, passenger_n = year_n
        add(f"{col}_year_{year}_missing_share", f"{miss}/{n} ({miss/n:.6%})" if n else "no rows")
        add(f"{col}_year_{year}_unknown_placeholder_rows", unknown_n)
        add(f"{col}_year_{year}_default_code_rows", default_n)
        add(f"{col}_year_{year}_TAXI_rows", taxi_n)
        add(f"{col}_year_{year}_PASSENGER_VEHICLE_rows", passenger_n)

presence_sql = " OR ".join(
    f"upper(trim(coalesce(cast({col} AS VARCHAR), ''))) = 'TAXI'" for col in VEHICLE_COLUMNS
)
passenger_sql = " OR ".join(
    f"upper(trim(coalesce(cast({col} AS VARCHAR), ''))) = 'PASSENGER VEHICLE'" for col in VEHICLE_COLUMNS
)
population_sql = f"({presence_sql}) OR ({passenger_sql})"
for year in YEARS:
    counts = con.execute(
        f"""SELECT count(*) FILTER (WHERE {presence_sql}) AS taxi_crashes,
                   count(*) FILTER (WHERE {passenger_sql}) AS passenger_crashes,
                   count(*) FILTER (WHERE {population_sql}) AS either_crashes
            FROM crashes WHERE year(crash_date) = ?""",
        [year],
    ).fetchone()
    add(f"plan_population_year_{year}_category_row_counts", f"TAXI={counts[0]}; PASSENGER VEHICLE={counts[1]}; either-category union={counts[2]}")

initial_total = con.execute(
    f"""SELECT count(*) FILTER (WHERE {presence_sql}) AS taxi_crashes,
               count(*) FILTER (WHERE {passenger_sql}) AS passenger_crashes,
               count(*) FILTER (WHERE {population_sql}) AS either_crashes
        FROM crashes WHERE year(crash_date) BETWEEN 2013 AND 2025"""
).fetchone()
add("initial_plan_population_2013_2025_category_row_counts", f"TAXI={initial_total[0]}; PASSENGER VEHICLE={initial_total[1]}; either-category union={initial_total[2]}")

private_car_sql = " OR ".join(
    f"upper(trim(coalesce(cast({col} AS VARCHAR), ''))) IN ({','.join(repr(x) for x in PRIVATE_CAR_CODES)})"
    for col in VEHICLE_COLUMNS
)
for year in YEARS:
    counts = con.execute(
        f"""SELECT count(*) FILTER (WHERE {presence_sql}) AS taxi_crashes,
                   count(*) FILTER (WHERE {private_car_sql}) AS private_car_proxy_crashes,
                   count(*) FILTER (WHERE ({presence_sql}) OR ({private_car_sql})) AS either_crashes
            FROM crashes WHERE year(crash_date) = ?""",
        [year],
    ).fetchone()
    add(f"final_population_year_{year}_category_row_counts", f"TAXI={counts[0]}; PRIVATE-CAR-TYPE PROXY={counts[1]}; either-category union={counts[2]}")

final_total = con.execute(
    f"""SELECT count(*) FILTER (WHERE {presence_sql}) AS taxi_crashes,
               count(*) FILTER (WHERE {private_car_sql}) AS private_car_proxy_crashes,
               count(*) FILTER (WHERE ({presence_sql}) OR ({private_car_sql})) AS either_crashes
        FROM crashes WHERE year(crash_date) BETWEEN 2013 AND 2025"""
).fetchone()
add("final_population_2013_2025_category_row_counts", f"TAXI={final_total[0]}; PRIVATE-CAR-TYPE PROXY={final_total[1]}; either-category union={final_total[2]}")

population_sql = f"({presence_sql}) OR ({private_car_sql})"
for col in VEHICLE_COLUMNS:
    norm = f"upper(trim(coalesce(cast({col} AS VARCHAR), '')))"
    for year in YEARS:
        n = con.execute(
            f"""SELECT count(*) FROM crashes
                WHERE year(crash_date) = ? AND {population_sql}
                  AND ({col} IS NULL OR trim(cast({col} AS VARCHAR)) = ''
                       OR {norm} IN ({','.join(repr(x) for x in UNKNOWN_WORDS)}))""",
            [year],
        ).fetchone()[0]
        add(f"{col}_within_final_plan_population_year_{year}_missing_or_unknown", n)
        defaults = con.execute(
            f"""SELECT count(*) FROM crashes
                WHERE year(crash_date) = ? AND {population_sql}
                  AND {norm} IN ({','.join(repr(x) for x in DEFAULT_WORDS)})""",
            [year],
        ).fetchone()[0]
        add(f"{col}_within_final_plan_population_year_{year}_default_codes", defaults)

# Diagnose whether the exact selected labels persist through the requested years.
# These are counts of vehicle-code cells, not crash or outcome results.
for year in YEARS:
    label_counts = con.execute(
        f"""SELECT upper(trim(cast(v.code AS VARCHAR))) AS label, count(*) AS n
            FROM crashes c, UNNEST([{', '.join('c.' + col for col in VEHICLE_COLUMNS)}]) AS v(code)
            WHERE year(c.crash_date) = ? AND v.code IS NOT NULL
              AND regexp_matches(upper(trim(cast(v.code AS VARCHAR))),
                  'TAXI|CAB|PASSENGER|SEDAN|CAR|STATION|SPORT UTILITY|SUV|LIMO')
            GROUP BY 1 ORDER BY n DESC, label""",
        [year],
    ).fetchall()
    add(f"vehicle_type_candidate_labels_year_{year}", "; ".join(f"{label}={n}" for label, n in label_counts) or "none")
    for col in VEHICLE_COLUMNS:
        for label in ["TAXI", *PRIVATE_CAR_CODES]:
            count = con.execute(
                f"""SELECT count(*) FROM crashes
                    WHERE year(crash_date) = ?
                      AND upper(trim(coalesce(cast({col} AS VARCHAR), ''))) = ?""",
                [year, label],
            ).fetchone()[0]
            add(f"{col}_year_{year}_selected_value_{label}_rows", count)

add(
    "vehicle_type_code1_to_5_impossible_value_assessment",
    "No authoritative allowed-code list is provided, so arbitrary rare or malformed labels cannot be classified as impossible; unmatched labels are left unassigned to either analysis group.",
)

common_check = pd.DataFrame(rows, columns=["fact", "value"])
for file_id, outcome_col in [(1, "number_of_persons_injured"), (2, "number_of_persons_killed")]:
    outcome_rows = []
    for category, condition in [("TAXI", presence_sql), ("PRIVATE-CAR-TYPE PROXY", private_car_sql)]:
        n_all = con.execute(
            f"""SELECT count(*) FROM crashes WHERE year(crash_date) BETWEEN 2013 AND 2025
                 AND ({condition}) AND {outcome_col} IS NULL"""
        ).fetchone()[0]
        outcome_rows.append({"fact": f"final_{category}_{outcome_col}_missing_on_category_population", "value": n_all})
        by_year = con.execute(
            f"""SELECT year(crash_date) AS year, count(*) AS missing_n
                 FROM crashes WHERE year(crash_date) BETWEEN 2013 AND 2025
                   AND ({condition}) AND {outcome_col} IS NULL
                 GROUP BY 1 ORDER BY 1"""
        ).fetchall()
        per_year = {y: n for y, n in by_year}
        for year in YEARS:
            outcome_rows.append(
                {"fact": f"final_{category}_{outcome_col}_missing_year_{year}", "value": per_year.get(year, 0)}
            )
    check = pd.concat([common_check, pd.DataFrame(outcome_rows)], ignore_index=True)
    check.to_csv(OUT / f"check_{file_id}.csv", index=False)
    print(f"Wrote {len(check)} data-check facts to check_{file_id}.csv")
