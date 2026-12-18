from pathlib import Path
import json

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
TEXT_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
MISSING_TEXT = {"", "UNKNOWN", "UNSPECIFIED", "NOT KNOWN", "NOT PROVIDED", "NOT AVAILABLE", "N/A", "NA", "NONE", "NULL", "UNKN"}
DEFAULT_TEXT = {"OTHER", "OTHER*", "OTHER VEHICLE"}


def add(rows, fact, value):
    rows.append({"fact": fact, "value": value})


def quote(name):
    return '"' + name.replace('"', '""') + '"'


def check(plan_id):
    plan = json.loads((OUT / f"plan_{plan_id}.json").read_text())
    con = duckdb.connect()
    parquet_path = str(DATA).replace("'", "''")
    con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{parquet_path}')")
    rows = []
    text_expr = " OR ".join(
        f"upper(trim(coalesce({quote(c)}, ''))) LIKE '%TRUCK%'" for c in TEXT_COLUMNS
    )
    overview = con.execute(
        """SELECT count(*) AS n, count(*) FILTER (WHERE crash_date IS NULL) AS no_date,
                  min(crash_date) AS min_date, max(crash_date) AS max_date
           FROM crashes"""
    ).fetchone()
    add(rows, "population_rows_all_file_years", int(overview[0]))
    add(rows, "rows_missing_crash_date", int(overview[1]))
    add(rows, "file_date_range", f"{overview[2]} through {overview[3]}")

    yearly = con.execute(
        """SELECT year(crash_date) AS year, count(*) AS rows,
                  min(crash_date) AS first_date, max(crash_date) AS last_date
           FROM crashes WHERE crash_date IS NOT NULL
           GROUP BY year ORDER BY year"""
    ).fetchdf()
    for row in yearly.itertuples(index=False):
        year = int(row.year)
        add(rows, f"rows_{year}", int(row.rows))
        add(rows, f"date_coverage_{year}", f"{row.first_date} through {row.last_date}")
        add(rows, f"partial_year_{year}", bool(row.first_date.month != 1 or row.first_date.day != 1 or row.last_date.month != 12 or row.last_date.day != 31))

    # For a killed-person filter, report missingness only; never tabulate or sum its values here.
    for col in ["crash_date", "number_of_persons_killed"]:
        missing_predicate = f"{quote(col)} IS NULL"
        total = con.execute(f"SELECT count(*) FROM crashes WHERE {missing_predicate}").fetchone()[0]
        add(rows, f"missing_rows_{col}_all", int(total))
        for row in con.execute(
            f"""SELECT year(crash_date) AS year, count(*) AS n,
                       count(*) FILTER (WHERE {missing_predicate}) AS missing
                FROM crashes WHERE crash_date IS NOT NULL GROUP BY year ORDER BY year"""
        ).fetchall():
            year, n, missing = map(int, row)
            add(rows, f"missing_rows_{col}_{year}", missing)
            add(rows, f"missing_share_{col}_{year}", f"{missing / n:.8f}")

    # Vehicle type fields are used only to identify a positive truck code. Unknown/blank
    # and fallback values are checked before filters, as required by the plan.
    all_years = [int(y) for y in yearly["year"].tolist()]
    for col in TEXT_COLUMNS:
        normalized = f"upper(trim(coalesce({quote(col)}, '')))"
        invalid = f"{normalized} IN ({', '.join(repr(v) for v in sorted(MISSING_TEXT))})"
        total = con.execute(f"SELECT count(*) FROM crashes WHERE {invalid}").fetchone()[0]
        add(rows, f"missing_or_unknown_rows_{col}_all", int(total))
        for value in sorted(DEFAULT_TEXT):
            n = con.execute(f"SELECT count(*) FROM crashes WHERE {normalized} = ?", [value]).fetchone()[0]
            add(rows, f"default_value_rows_{col}_{value}_all", int(n))
            for year, in con.execute(
                f"SELECT DISTINCT year(crash_date) FROM crashes WHERE crash_date IS NOT NULL ORDER BY 1"
            ).fetchall():
                year = int(year)
                count = con.execute(
                    f"SELECT count(*) FROM crashes WHERE year(crash_date) = ? AND {normalized} = ?",
                    [year, value],
                ).fetchone()[0]
                add(rows, f"default_value_rows_{col}_{year}_{value}", int(count))
        by_year_missing = con.execute(
            f"""SELECT year(crash_date) AS year, count(*) AS n,
                       count(*) FILTER (WHERE {invalid}) AS missing
                FROM crashes WHERE crash_date IS NOT NULL GROUP BY year ORDER BY year"""
        ).fetchall()
        for year, n, missing in by_year_missing:
            year, n, missing = int(year), int(n), int(missing)
            add(rows, f"missing_or_unknown_rows_{col}_{year}", missing)
            add(rows, f"missing_or_unknown_share_{col}_{year}", f"{missing / n:.8f}")
        truck_values = [r[0] for r in con.execute(
            f"SELECT DISTINCT {normalized} FROM crashes WHERE crash_date IS NOT NULL AND {normalized} LIKE '%TRUCK%' ORDER BY 1"
        ).fetchall()]
        truck_counts = {
            (value, int(year)): int(n)
            for value, year, n in con.execute(
                f"""SELECT {normalized} AS value, year(crash_date) AS year, count(*) AS n
                    FROM crashes WHERE crash_date IS NOT NULL AND {normalized} LIKE '%TRUCK%'
                    GROUP BY value, year"""
            ).fetchall()
        }
        for value in truck_values:
            for year in all_years:
                add(rows, f"selected_truck_code_rows_{col}_{year}_{value}", truck_counts.get((value, year), 0))

    pd.DataFrame(rows).to_csv(OUT / f"check_{plan_id}.csv", index=False)
    con.close()


for plan_id in (1, 2):
    check(plan_id)
