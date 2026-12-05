from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"

con = duckdb.connect()
data_path = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{data_path}')")

all_years = con.execute(
    """
    SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
           COUNT(*) AS rows,
           MIN(crash_date) AS first_date,
           MAX(crash_date) AS last_date
    FROM crashes
    WHERE crash_date IS NOT NULL
    GROUP BY 1 ORDER BY 1
    """
).df()
year_values = list(range(2013, 2026))
year_sql = ",".join(str(y) for y in year_values)

zip_summary = con.execute(
    f"""
    WITH scoped AS (
      SELECT TRIM(COALESCE(CAST(zip_code AS VARCHAR), '')) AS z
      FROM crashes
      WHERE crash_date IS NOT NULL
        AND EXTRACT(YEAR FROM crash_date)::INTEGER IN ({year_sql})
    ), classified AS (
      SELECT z,
        CASE WHEN z = '' OR UPPER(z) IN ('UNKNOWN','UNK','N/A','NA','NULL','NONE','MISSING','UNAVAILABLE')
                   OR NOT REGEXP_MATCHES(z, '^[0-9]{{5}}$')
             THEN 1 ELSE 0 END AS invalid,
        CASE WHEN z IN ('0','00000') THEN 1 ELSE 0 END AS default_value
      FROM scoped
    )
    SELECT COUNT(*) AS scoped_rows,
           SUM(invalid) AS invalid_rows,
           SUM(default_value) AS default_rows,
           COUNT(DISTINCT CASE WHEN invalid = 0 THEN z END) AS valid_zip_count
    FROM classified
    """
).fetchone()

zip_population_rows = int(
    con.execute(
        f"""
        SELECT COUNT(*) FROM crashes
        WHERE crash_date IS NOT NULL
          AND EXTRACT(YEAR FROM crash_date)::INTEGER IN ({year_sql})
          AND REGEXP_MATCHES(TRIM(COALESCE(CAST(zip_code AS VARCHAR), '')), '^[0-9]{{5}}$')
        """
    ).fetchone()[0]
)

for option_id, outcome in [(1, None), (2, "number_of_persons_injured"), (3, "number_of_persons_killed")]:
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": value})

    population = "rows in planned years with a five-digit ZIP code"
    if outcome is not None:
        population += f" and a nonmissing {outcome}"

    total_rows = int(
        con.execute(
            f"""
            SELECT COUNT(*) FROM crashes
            WHERE crash_date IS NOT NULL
              AND EXTRACT(YEAR FROM crash_date)::INTEGER IN ({year_sql})
            AND REGEXP_MATCHES(TRIM(COALESCE(CAST(zip_code AS VARCHAR), '')), '^[0-9]{{5}}$')
            {f'AND {outcome} IS NOT NULL' if outcome else ''}
            """
        ).fetchone()[0]
    )
    add("planned_population_rows_all_years", total_rows)

    per_year = con.execute(
        f"""
        SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year, COUNT(*) AS rows
        FROM crashes
        WHERE crash_date IS NOT NULL
          AND EXTRACT(YEAR FROM crash_date)::INTEGER IN ({year_sql})
          AND REGEXP_MATCHES(TRIM(COALESCE(CAST(zip_code AS VARCHAR), '')), '^[0-9]{{5}}$')
          {f'AND {outcome} IS NOT NULL' if outcome else ''}
        GROUP BY 1 ORDER BY 1
        """
    ).fetchall()
    for year, count in per_year:
        add(f"planned_population_rows_{int(year)}", int(count))

    add("crash_date_missing_rows_unassignable_to_year", int(con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]))
    add("dated_rows_in_plan_years_before_zip_filter", int(zip_summary[0]))
    add("zip_code_invalid_or_missing_rows_before_zip_filter", int(zip_summary[1]))
    add("zip_code_default_value_rows_0_or_00000", int(zip_summary[2]))
    add("valid_zip_code_distinct_count", int(zip_summary[3]))
    add("rows_retained_after_five_digit_zip_filter", zip_population_rows)
    add("zip_code_missing_rows_in_grouped_population", 0)
    add("zip_code_handling_decision", "exclude missing/non-five-digit ZIP values; group retained rows by five-digit ZIP")

    if outcome is not None:
        missing = int(
            con.execute(
                f"""
                SELECT COUNT(*) FROM crashes
                WHERE crash_date IS NOT NULL
                  AND EXTRACT(YEAR FROM crash_date)::INTEGER IN ({year_sql})
                  AND {outcome} IS NULL
                """
            ).fetchone()[0]
        )
        add(f"{outcome}_missing_rows_in_all_dated_plan_years", missing)

    for row in all_years.itertuples(index=False):
        y = int(row.year)
        first, last = pd.Timestamp(row.first_date), pd.Timestamp(row.last_date)
        complete_bounds = first.month == 1 and first.day == 1 and last.month == 12 and last.day == 31
        add(
            f"year_{y}_observed_date_bounds_and_calendar_coverage",
            f"{first.date()} to {last.date()}; {'bounds span the full calendar year' if complete_bounds else 'partial year by observed date bounds'}",
        )

    add("population_definition", population)
    add("partial_year_2012_rows_excluded", int(con.execute("SELECT COUNT(*) FROM crashes WHERE EXTRACT(YEAR FROM crash_date) = 2012").fetchone()[0]))
    add("partial_year_2026_rows_excluded", int(con.execute("SELECT COUNT(*) FROM crashes WHERE EXTRACT(YEAR FROM crash_date) = 2026").fetchone()[0]))
    pd.DataFrame(facts).to_csv(OUT / f"check_{option_id}.csv", index=False)

con.close()
