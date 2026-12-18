import csv
from datetime import date
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
OUTCOME_COLUMNS = [
    "number_of_persons_injured",
    "number_of_persons_killed",
]

con = duckdb.connect()
parquet_literal = str(PARQUET).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{parquet_literal}')")

# Only crash_date is used to determine calendar-year coverage and the plan's
# season-year population. Outcome fields are touched only for option 1's
# prescribed missingness check, never to calculate outcomes here.
date_summary = con.execute(
    """
    SELECT min(crash_date), max(crash_date),
           count(*) FILTER (WHERE crash_date IS NULL)
    FROM crashes
    """
).fetchone()
first_date, last_date, missing_dates = date_summary
if first_date is None:
    raise RuntimeError("No nonmissing crash_date values")

first_year, last_year = first_date.year, last_date.year
partial_calendar_years = [first_year] if first_date > date(first_year, 1, 1) else []
if last_date < date(last_year, 12, 31) and last_year not in partial_calendar_years:
    partial_calendar_years.append(last_year)

complete_season_years = [
    year for year in range(first_year - 1, last_year + 1)
    if first_date <= date(year, 1, 2)
    and last_date >= date(year + 1, 1, 1)
]
# Clamp candidate season years to those for which the data's observed date
# range reaches both boundaries. A season year is Jan 2 through Jan 1 next year.
complete_season_years = [
    year for year in complete_season_years
    if f"{year:04d}-01-02" >= first_date.strftime("%Y-%m-%d")
    and f"{year + 1:04d}-01-01" <= last_date.strftime("%Y-%m-%d")
]
if not complete_season_years:
    raise RuntimeError("No complete season years in the observed date range")

low, high = min(complete_season_years), max(complete_season_years)
where_years = f"season_year BETWEEN {low} AND {high}"
season_expr = "CASE WHEN month(crash_date) = 1 AND day(crash_date) = 1 THEN year(crash_date) - 1 ELSE year(crash_date) END"
period_expr = "CASE WHEN (month(crash_date) = 12 AND day(crash_date) >= 24) OR (month(crash_date) = 1 AND day(crash_date) = 1) THEN 'holiday' ELSE 'other_days' END"

population = con.execute(
    f"""
    SELECT {season_expr} AS season_year, {period_expr} AS period, count(*) AS rows
    FROM crashes
    WHERE crash_date IS NOT NULL
      AND {season_expr} BETWEEN {low} AND {high}
    GROUP BY season_year, period
    ORDER BY season_year, period
    """
).fetchall()

sentinels = ["1900-01-01", "0001-01-01", "1970-01-01", "9999-12-31"]
sentinel_sql = ", ".join(f"DATE '{s}'" for s in sentinels)
date_sentinel_counts = con.execute(
    f"""
    SELECT CAST(crash_date AS VARCHAR), count(*)
    FROM crashes
    WHERE crash_date IN ({sentinel_sql})
      AND {season_expr} BETWEEN {low} AND {high}
    GROUP BY crash_date ORDER BY crash_date
    """
).fetchall()

facts = []
def add(fact, value):
    facts.append((fact, str(value)))

add("nonmissing_crash_date_range", f"{first_date} through {last_date}")
add("rows_with_missing_crash_date_all_file", missing_dates)
add("partial_calendar_years_by_observed_first_or_last_date", partial_calendar_years or "none")
add("complete_season_years_selected", complete_season_years)
add("season_year_definition", "y spans Jan 2 of y through Jan 1 of y+1; Jan 1 is assigned to season y-1")
add("date_value_type_limitation", "DATE values cannot encode impossible calendar dates; unknowns parsed as NULL are counted above")
add("default_date_sentinels_in_selected_season_years", date_sentinel_counts or "none found among 1900-01-01, 0001-01-01, 1970-01-01, 9999-12-31")
for year in complete_season_years:
    counts = {period: n for y, period, n in population if y == year}
    add(f"population_rows_season_year_{year}_all_periods", sum(counts.values()))
    add(f"population_rows_season_year_{year}_holiday", counts.get("holiday", 0))
    add(f"population_rows_season_year_{year}_other_days", counts.get("other_days", 0))

base_facts = list(facts)
for option_id in (1, 2):
    local_facts = list(base_facts)
    if option_id == 1:
        for column in OUTCOME_COLUMNS:
            missing_by_period = con.execute(
                f"""
                SELECT {season_expr} AS season_year, {period_expr} AS period,
                       count(*) FILTER (WHERE {column} IS NULL) AS missing_rows
                FROM crashes
                WHERE crash_date IS NOT NULL
                  AND {season_expr} BETWEEN {low} AND {high}
                GROUP BY season_year, period
                ORDER BY season_year, period
                """
            ).fetchall()
            for year, period, missing_count in missing_by_period:
                local_facts.append((f"missing_{column}_season_year_{year}_{period}", str(missing_count)))
        any_missing = con.execute(
            f"""
            SELECT {season_expr} AS season_year, {period_expr} AS period,
                   count(*) FILTER (WHERE number_of_persons_injured IS NULL
                                    OR number_of_persons_killed IS NULL) AS excluded_rows
            FROM crashes
            WHERE crash_date IS NOT NULL
              AND {season_expr} BETWEEN {low} AND {high}
            GROUP BY season_year, period
            ORDER BY season_year, period
            """
        ).fetchall()
        for year, period, excluded_count in any_missing:
            local_facts.append((f"rows_excluded_any_missing_outcome_season_year_{year}_{period}", str(excluded_count)))
        excluded_by_year = {}
        for year, _period, excluded_count in any_missing:
            excluded_by_year[year] = excluded_by_year.get(year, 0) + excluded_count
        for year in complete_season_years:
            raw_rows = sum(n for y, _period, n in population if y == year)
            local_facts.append((f"rows_excluded_any_missing_outcome_season_year_{year}_all_periods", str(excluded_by_year.get(year, 0))))
            local_facts.append((f"complete_outcome_crash_rows_season_year_{year}", str(raw_rows - excluded_by_year.get(year, 0))))
        local_facts.append(("total_rows_excluded_any_missing_outcome_selected_population", str(sum(excluded_by_year.values()))))
    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(local_facts)
