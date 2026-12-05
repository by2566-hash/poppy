import csv
import duckdb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = str(ROOT / "data" / "crashes.parquet")
OUT = Path(__file__).resolve().parent
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]

con = duckdb.connect()
escaped_data = DATA.replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{escaped_data}')")
bounds = con.execute("SELECT min(crash_date), max(crash_date) FROM crashes").fetchone()
first_date, last_date = bounds
year_rows = con.execute(
    "SELECT year(crash_date) AS yr, count(*) AS n, min(crash_date), max(crash_date) "
    "FROM crashes WHERE crash_date IS NOT NULL GROUP BY yr ORDER BY yr"
).fetchall()
years = [r[0] for r in year_rows]
year_sql = ",".join(str(int(y)) for y in years)
if not year_sql:
    raise RuntimeError("No non-null crash_date years found")
partial_years = [
    y for y in years
    if (y == first_date.year and first_date.month != 1) or
       (y == last_date.year and (last_date.month != 12 or last_date.day != 31))
]
complete_years = [y for y in years if y not in partial_years]
complete_year_sql = ",".join(str(int(y)) for y in complete_years)

factor_checks = []
for col in FACTORS:
    factor_checks.append(
        f"count(*) FILTER (WHERE {col} IS NULL OR trim({col}) = '' OR "
        f"lower(trim({col})) IN ('unknown','unspecified','not reported','not known','n/a','na','none','null','-')) "
        f"AS {col}_missing_like, "
        f"count(*) FILTER (WHERE lower(trim(coalesce({col},''))) = 'unspecified') AS {col}_default"
    )
factor_stats = ", ".join(factor_checks)
factor_check = con.execute(
    f"SELECT count(*) AS all_rows, {factor_stats}, "
    "count(*) FILTER (WHERE " + " AND ".join(
        f"({c} IS NULL OR trim({c}) = '' OR lower(trim({c})) IN "
        "('unknown','unspecified','not reported','not known','n/a','na','none','null','-'))"
        for c in FACTORS
    ) + ") AS no_usable_factor_rows "
    f"FROM crashes WHERE year(crash_date) IN ({complete_year_sql})"
).fetchone()

factor_match = " OR ".join(
    f"lower(trim(coalesce({c},''))) = 'driver inattention/distraction'" for c in FACTORS
)
has_usable_factor = " OR ".join(
    f"({c} IS NOT NULL AND trim({c}) <> '' AND lower(trim({c})) NOT IN "
    "('unknown','unspecified','not reported','not known','n/a','na','none','null','-'))"
    for c in FACTORS
)

stats = {}
for plan_id in (1, 2, 3):
    rows = []

    def add(fact, value):
        rows.append((fact, value))

    complete_dates = [r for r in year_rows if r[0] in complete_years]
    add("file_min_crash_date_in_final_plan_years", complete_dates[0][2])
    add("file_max_crash_date_in_final_plan_years", complete_dates[-1][3])
    add("file_min_crash_date_all_represented_years", first_date)
    add("file_max_crash_date_all_represented_years", last_date)
    add("represented_calendar_years", ",".join(map(str, years)))
    add("observed_partial_years_excluded", ",".join(map(str, partial_years)) or "none")
    add("final_plan_complete_years", ",".join(map(str, complete_years)))

    if plan_id in (1, 2):
        population_where = "TRUE" if plan_id == 1 else f"({has_usable_factor})"
        pop_name = "all_crash_rows" if plan_id == 1 else "crashes_with_at_least_one_usable_factor"
        pop_count = con.execute(
            f"SELECT count(*) FROM crashes WHERE year(crash_date) IN ({complete_year_sql}) AND {population_where}"
        ).fetchone()[0]
        add(f"population_rows_{pop_name}_all_plan_years", pop_count)
        per_year = con.execute(
            f"SELECT year(crash_date), count(*) FROM crashes WHERE year(crash_date) IN ({complete_year_sql}) "
            f"AND {population_where} GROUP BY 1 ORDER BY 1"
        ).fetchall()
        for yr, n in per_year:
            add(f"population_rows_{pop_name}_{yr}", n)
        # Factor-field completeness is assessed before the distraction/reportable-factor filters.
        for idx, col in enumerate(FACTORS):
            missing, default = factor_check[1 + idx * 2: 3 + idx * 2]
            add(f"{col}_missing_like_rows_before_factor_filter", missing)
            add(f"{col}_unspecified_default_rows_before_factor_filter", default)
        add("rows_with_no_usable_factor_value_before_factor_filter", factor_check[-1])
    else:
        pop_count = con.execute(
            f"SELECT count(*) FROM crashes WHERE year(crash_date) IN ({complete_year_sql}) AND ({factor_match})"
        ).fetchone()[0]
        add("population_rows_distraction_factor_recorded_all_plan_years", pop_count)
        per_year = con.execute(
            f"SELECT year(crash_date), count(*) FROM crashes WHERE year(crash_date) IN ({complete_year_sql}) "
            f"AND ({factor_match}) GROUP BY 1 ORDER BY 1"
        ).fetchall()
        for yr, n in per_year:
            add(f"population_rows_distraction_factor_recorded_{yr}", n)
        # The filter columns are checked before applying the distraction filter.
        for idx, col in enumerate(FACTORS):
            missing, default = factor_check[1 + idx * 2: 3 + idx * 2]
            add(f"{col}_missing_like_rows_before_factor_filter", missing)
            add(f"{col}_unspecified_default_rows_before_factor_filter", default)
        # The outcome check is missingness only, within the final plan's crash population.
        outcome_missing = con.execute(
            f"SELECT count(*) FILTER (WHERE number_of_persons_injured IS NULL) FROM crashes "
            f"WHERE year(crash_date) IN ({complete_year_sql}) AND ({factor_match})"
        ).fetchone()[0]
        add("number_of_persons_injured_missing_rows_in_distraction_population", outcome_missing)

    for yr, n, ymin, ymax in year_rows:
        add(f"all_crash_rows_{yr}", n)
        add(f"observed_date_span_{yr}", f"{ymin} to {ymax}")

    path = OUT / f"check_{plan_id}.csv"
    with path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(rows)
    stats[plan_id] = rows

con.close()
