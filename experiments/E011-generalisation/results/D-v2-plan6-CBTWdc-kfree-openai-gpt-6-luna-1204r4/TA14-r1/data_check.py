import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
VEHICLE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = ["", "UNKNOWN", "UNKN", "UNK", "UNSPECIFIED", "NOT SPECIFIED", "NOT KNOWN", "NOT REPORTED", "NOT PROVIDED", "N/A", "NA", "NONE", "NULL"]
DEFAULT = ["UNKNOWN", "UNKN", "UNK", "UNSPECIFIED", "NOT SPECIFIED", "OTHER", "N/A", "NA", "NONE", "0"]

con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{PARQUET.as_posix()}')")
date_span = con.execute("""
    SELECT min(crash_date), max(crash_date) FROM crashes WHERE crash_date IS NOT NULL
""").fetchone()
year_bounds = con.execute("""
    SELECT year(crash_date) AS yr, min(crash_date), max(crash_date), count(*) AS n
    FROM crashes WHERE crash_date IS NOT NULL GROUP BY yr ORDER BY yr
""").fetchdf()
years = [int(y) for y in year_bounds["yr"]]
records = {1: [], 2: []}


def add(plan, fact, value):
    records[plan].append({"fact": fact, "value": str(value)})


add(1, "date_span", f"{date_span[0]} through {date_span[1]}")
add(2, "date_span", f"{date_span[0]} through {date_span[1]}")
date_missing = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
add(1, "crash_date_missing_rows", int(date_missing))
add(2, "crash_date_missing_rows", int(date_missing))
for row in year_bounds.itertuples(index=False):
    yr, first, last, n = int(row.yr), row[1], row[2], int(row.n)
    expected_first = pd.Timestamp(year=yr, month=1, day=1).date()
    expected_last = pd.Timestamp(year=yr, month=12, day=31).date()
    partial = pd.Timestamp(first).date() != expected_first or pd.Timestamp(last).date() != expected_last
    bounds = f"{first} to {last}; {'PARTIAL' if partial else 'full calendar-year date span'}"
    add(1, f"year_{yr}_coverage", bounds)
    add(2, f"year_{yr}_coverage", bounds)
    add(1, f"year_{yr}_population_rows", n)
    add(2, f"year_{yr}_population_rows", n)

for plan in (1, 2):
    population = "TRUE" if plan == 1 else "truck_any"
    vehicle_values = ", ".join(f"upper(trim(coalesce({c}, '')))" for c in VEHICLE_COLS)
    truck_expr = " OR ".join(f"upper(trim(coalesce({c}, ''))) LIKE '%TRUCK%'" for c in VEHICLE_COLS)
    if plan == 1:
        con.execute(f"CREATE OR REPLACE TEMP VIEW plan_pop AS SELECT *, ({truck_expr}) AS truck_any FROM crashes WHERE crash_date IS NOT NULL")
    else:
        con.execute(f"CREATE OR REPLACE TEMP VIEW plan_pop AS SELECT *, ({truck_expr}) AS truck_any FROM crashes WHERE crash_date IS NOT NULL")

    # The base population is all dated crash rows; these counts describe eligibility,
    # not fatal-crash outcomes.
    truck_counts = con.execute("""
        SELECT year(crash_date) AS yr, count(*) FILTER (WHERE truck_any) AS n_truck
        FROM plan_pop GROUP BY yr ORDER BY yr
    """).fetchall()
    for yr, n_truck in truck_counts:
        add(plan, f"year_{yr}_truck_involved_rows", int(n_truck))

    for col in VEHICLE_COLS:
        add(plan, f"{col}_impossible_value_assessment", "Not countable from supplied schema: free-text vehicle labels have no authoritative valid-value list to define impossible values")
        for yr in years:
            # Filter-column checks are on all dated rows, before the truck filter.
            row = con.execute(f"""
                SELECT count(*) AS n,
                       count(*) FILTER (WHERE {col} IS NULL OR upper(trim({col})) IN ({','.join(repr(x) for x in UNKNOWN)})) AS missing,
                       count(*) FILTER (WHERE upper(trim(coalesce({col}, ''))) IN ({','.join(repr(x) for x in DEFAULT)})) AS defaulted,
                       count(*) FILTER (WHERE upper(trim(coalesce({col}, ''))) LIKE '%TRUCK%') AS truck_labeled
                FROM plan_pop WHERE year(crash_date) = ?
            """, [yr]).fetchone()
            n, missing, defaulted, truck_labeled = map(int, row)
            add(plan, f"year_{yr}_{col}_missing_rows", f"{missing} of {n} ({missing/n:.6%}); missing tokens: NULL, blank, or recognized unknown/unspecified forms")
            add(plan, f"year_{yr}_{col}_default_rows", f"{defaulted} of {n} ({defaulted/n:.6%}); default tokens include UNKNOWN/UNKN/UNK, UNSPECIFIED, OTHER, N/A, NONE, and 0")
            add(plan, f"year_{yr}_{col}_selected_truck_rows", truck_labeled)
        totals = con.execute(f"""
            SELECT count(*) AS n,
                   count(*) FILTER (WHERE {col} IS NULL OR upper(trim({col})) IN ({','.join(repr(x) for x in UNKNOWN)})) AS missing,
                   count(*) FILTER (WHERE upper(trim(coalesce({col}, ''))) IN ({','.join(repr(x) for x in DEFAULT)})) AS defaulted,
                   count(*) FILTER (WHERE upper(trim(coalesce({col}, ''))) LIKE '%TRUCK%') AS truck_labeled
            FROM plan_pop
        """).fetchone()
        n, missing, defaulted, truck_labeled = map(int, totals)
        add(plan, f"all_years_{col}_missing_rows", f"{missing} of {n} ({missing/n:.6%})")
        add(plan, f"all_years_{col}_default_rows", f"{defaulted} of {n} ({defaulted/n:.6%}); default tokens include UNKNOWN/UNKN/UNK, UNSPECIFIED, OTHER, N/A, NONE, and 0")
        add(plan, f"all_years_{col}_selected_truck_rows", truck_labeled)

    if plan == 1:
        death_scope = "plan_pop"
    else:
        death_scope = "(SELECT * FROM plan_pop WHERE truck_any)"
    for yr in years:
        n, missing = con.execute(f"""
            SELECT count(*), count(*) FILTER (WHERE number_of_persons_killed IS NULL)
            FROM {death_scope} WHERE year(crash_date) = ?
        """, [yr]).fetchone()
        add(plan, f"year_{yr}_number_of_persons_killed_missing_rows", f"{int(missing)} of {int(n)} population rows")
    n, missing = con.execute(f"""
        SELECT count(*), count(*) FILTER (WHERE number_of_persons_killed IS NULL)
        FROM {death_scope}
    """).fetchone()
    add(plan, "all_years_number_of_persons_killed_missing_rows", f"{int(missing)} of {int(n)} population rows")

    all_missing_expr = " AND ".join(
        f"({c} IS NULL OR upper(trim({c})) IN ({','.join(repr(x) for x in UNKNOWN)}))" for c in VEHICLE_COLS
    )
    combined = con.execute(f"""
        SELECT year(crash_date) AS yr,
               count(*) FILTER (WHERE truck_any) AS truck_yes,
               count(*) FILTER (WHERE NOT truck_any) AS truck_no,
               count(*) FILTER (WHERE NOT ({all_missing_expr})) AS has_some_vehicle_label
        FROM plan_pop GROUP BY yr ORDER BY yr
    """).fetchall()
    for yr, yes, no, has_some in combined:
        add(plan, f"year_{yr}_truck_any_group_counts", f"truck-labeled yes={int(yes)}; no matching truck label={int(no)}")
        add(plan, f"year_{yr}_all_vehicle_codes_missing_rows", int(year_bounds.loc[year_bounds.yr == yr, "n"].iloc[0]) - int(has_some))

for plan, rows in records.items():
    pd.DataFrame(rows, columns=["fact", "value"]).to_csv(OUT / f"check_{plan}.csv", index=False)

print(json.dumps({"years": years, "rows_checked": {k: len(v) for k, v in records.items()}}, indent=2))
