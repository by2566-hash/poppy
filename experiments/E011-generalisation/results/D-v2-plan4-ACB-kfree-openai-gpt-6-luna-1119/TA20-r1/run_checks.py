import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
PARQUET = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"


def run_plan(plan_id, outcome_column=None):
    con = duckdb.connect()
    parquet_sql = str(PARQUET).replace("'", "''")
    con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{parquet_sql}')")
    # This first pass uses only the date field to determine year coverage.
    coverage = con.execute(
        """
        SELECT year(crash_date) AS yr, min(crash_date) AS first_date,
               max(crash_date) AS last_date, count(*) AS file_rows
        FROM crashes GROUP BY yr ORDER BY yr
        """
    ).df()
    coverage["full_year"] = coverage.apply(
        lambda r: str(r.first_date)[:10] == f"{int(r.yr):04d}-01-01"
        and str(r.last_date)[:10] == f"{int(r.yr):04d}-12-31",
        axis=1,
    )
    years = [int(y) for y in coverage.loc[coverage.full_year, "yr"]]
    years_sql = ",".join(str(y) for y in years) or "NULL"

    # Only the date, borough filter, street grouping, and (for plan 2) the
    # specified injury field are accessed in the plan's full years.
    base = f"""
        SELECT crash_date, borough, on_street_name
        {', ' + outcome_column if outcome_column else ''}
        FROM crashes WHERE year(crash_date) IN ({years_sql})
    """
    year_counts = con.execute(
        f"""SELECT year(crash_date) AS yr, count(*) AS rows_in_year,
                   count(*) FILTER (WHERE upper(trim(coalesce(borough, ''))) = 'MANHATTAN') AS manhattan_rows
            FROM ({base}) q GROUP BY yr ORDER BY yr"""
    ).df()

    borough_check = con.execute(
        f"""SELECT
            count(*) FILTER (WHERE borough IS NULL OR trim(borough) = '') AS missing,
            count(*) FILTER (WHERE lower(trim(coalesce(borough, ''))) IN
                ('unknown', 'unk', 'n/a', 'na', 'not known', 'unspecified')) AS unknown,
            count(*) FILTER (WHERE borough IS NOT NULL AND trim(borough) <> '' AND
                upper(trim(borough)) NOT IN ('MANHATTAN','BRONX','BROOKLYN','QUEENS','STATEN ISLAND')) AS impossible_or_default
            FROM ({base}) q"""
    ).fetchone()
    street_check = con.execute(
        f"""SELECT
            count(*) FILTER (WHERE on_street_name IS NULL OR trim(on_street_name) = '') AS missing,
            count(*) FILTER (WHERE lower(trim(coalesce(on_street_name, ''))) IN
                ('unknown', 'unk', 'n/a', 'na', 'not known', 'unspecified', 'unknown street')) AS unknown,
            count(*) FILTER (WHERE lower(trim(coalesce(on_street_name, ''))) IN
                ('-', '--', '0', 'none', 'null', 'not applicable')) AS default_value
            FROM ({base}) q WHERE upper(trim(coalesce(borough, ''))) = 'MANHATTAN'"""
    ).fetchone()
    rows_pop = con.execute(
        f"""SELECT count(*) FROM ({base}) q
            WHERE upper(trim(coalesce(borough, ''))) = 'MANHATTAN'"""
    ).fetchone()[0]
    street_missing_filter = """on_street_name IS NULL OR trim(on_street_name) = '' OR
        lower(trim(on_street_name)) IN ('unknown','unk','n/a','na','not known',
        'unspecified','unknown street','-','--','0','none','null','not applicable')"""
    street_usable = con.execute(
        f"""SELECT count(*) FROM ({base}) q
            WHERE upper(trim(coalesce(borough, ''))) = 'MANHATTAN'
            AND NOT ({street_missing_filter})"""
    ).fetchone()[0]
    usable_by_year = con.execute(
        f"""SELECT year(crash_date) AS yr, count(*) AS rows
            FROM ({base}) q
            WHERE upper(trim(coalesce(borough, ''))) = 'MANHATTAN'
              AND NOT ({street_missing_filter})
            GROUP BY yr ORDER BY yr"""
    ).df()
    facts = [
        ("full_calendar_years_selected", ",".join(map(str, years))),
        ("crash_date_missing_rows_no_assignable_year", int(con.execute(
            "SELECT count(*) FROM crashes WHERE crash_date IS NULL"
        ).fetchone()[0])),
        ("year_coverage_min_max_rows", json.dumps([
            {"year": int(r.yr), "first_date": str(r.first_date)[:10],
             "last_date": str(r.last_date)[:10], "file_rows": int(r.file_rows),
             "full_calendar_year": bool(r.full_year)}
            for r in coverage.itertuples(index=False)
        ])),
        ("manhattan_rows_before_street_filter_total", int(rows_pop)),
        ("population_rows_total_usable_manhattan_street", int(street_usable)),
        ("population_rows_per_year", json.dumps([
            {"year": int(r.yr), "rows": int(r.rows)}
            for r in usable_by_year.itertuples(index=False)
        ])),
        ("manhattan_rows_before_street_filter_per_year", json.dumps([
            {"year": int(r.yr), "rows": int(r.manhattan_rows)}
            for r in year_counts.itertuples(index=False)
        ])),
        ("all_rows_per_selected_year", json.dumps([
            {"year": int(r.yr), "rows": int(r.rows_in_year)}
            for r in year_counts.itertuples(index=False)
        ])),
        ("borough_missing_rows_before_filter", int(borough_check[0])),
        ("borough_unknown_rows_before_filter", int(borough_check[1])),
        ("borough_impossible_or_default_rows_before_filter", int(borough_check[2])),
        ("on_street_missing_rows_in_manhattan_population", int(street_check[0])),
        ("on_street_unknown_rows_in_manhattan_population", int(street_check[1])),
        ("on_street_default_value_rows_in_manhattan_population", int(street_check[2])),
        ("on_street_usable_rows_in_manhattan_population", int(street_usable)),
    ]
    if outcome_column:
        missing = con.execute(
            f"""SELECT count(*) FROM ({base}) q
                WHERE upper(trim(coalesce(borough, ''))) = 'MANHATTAN'
                AND ({street_missing_filter})
                AND {outcome_column} IS NULL"""
        ).fetchone()[0]
        facts.append((f"{outcome_column}_missing_rows_in_population", int(missing)))
    pd.DataFrame(facts, columns=["fact", "value"]).to_csv(OUT / f"check_{plan_id}.csv", index=False)
    con.close()


run_plan(1)
run_plan(2, "number_of_persons_injured")
