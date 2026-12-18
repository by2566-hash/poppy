import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
PARQUET = str(ROOT / "data" / "crashes.parquet").replace("'", "''")


def query(sql):
    return duckdb.sql(sql).fetchall()


annual = query(
    f"""
    SELECT year(crash_date) AS yr, min(crash_date), max(crash_date), count(*)
    FROM read_parquet('{PARQUET}')
    WHERE crash_date IS NOT NULL
    GROUP BY yr
    ORDER BY yr
    """
)
complete_years = [
    int(yr)
    for yr, first_day, last_day, _ in annual
    if first_day.month == 1
    and first_day.day == 1
    and last_day.month == 12
    and last_day.day == 31
]
partial_years = [
    f"{yr}: {first_day.isoformat()} through {last_day.isoformat()}"
    for yr, first_day, last_day, _ in annual
    if not (
        first_day.month == 1
        and first_day.day == 1
        and last_day.month == 12
        and last_day.day == 31
    )
]

if not complete_years:
    raise RuntimeError("No complete calendar years found from crash_date coverage")
year_sql = ",".join(str(year) for year in complete_years)

for plan_id in (1, 2, 3):
    plan = json.loads((OUT / f"plan_{plan_id}.json").read_text())
    outcomes = (
        ["number_of_pedestrians_injured", "number_of_pedestrians_killed"]
        if plan_id in (1, 3)
        else ["number_of_pedestrians_killed"]
    )
    complete_outcomes = " AND ".join(f"{column} IS NOT NULL" for column in outcomes)
    base = f"""
        FROM read_parquet('{PARQUET}')
        WHERE crash_date IS NOT NULL
          AND year(crash_date) IN ({year_sql})
    """
    scoped = query(
        f"""
        SELECT
          count(*) AS rows_with_date_in_complete_years,
          count(*) FILTER (WHERE crash_time IS NULL) AS missing_time,
          count(*) FILTER (WHERE crash_time = TIME '00:00:00') AS midnight_time,
          count(*) FILTER (WHERE crash_time IS NOT NULL AND {complete_outcomes}) AS population_rows
        {base}
        """
    )[0]
    year_rows = query(
        f"""
        SELECT year(crash_date), count(*) AS rows_with_date,
               count(*) FILTER (WHERE crash_time IS NULL) AS missing_time,
               count(*) FILTER (WHERE crash_time = TIME '00:00:00') AS midnight_time,
               count(*) FILTER (WHERE crash_time IS NOT NULL AND {complete_outcomes}) AS population_rows
        {base}
        GROUP BY 1 ORDER BY 1
        """
    )
    date_missing = query(
        f"""SELECT count(*) FROM read_parquet('{PARQUET}') WHERE crash_date IS NULL"""
    )[0][0]
    date_sentinels = query(
        f"""
        SELECT count(*) FROM read_parquet('{PARQUET}')
        WHERE crash_date IN (DATE '0001-01-01', DATE '1900-01-01', DATE '1970-01-01')
        """
    )[0][0]
    outcome_missing = {
        column: query(
            f"""SELECT count(*) FROM read_parquet('{PARQUET}')
                WHERE crash_date IS NOT NULL AND year(crash_date) IN ({year_sql})
                  AND {column} IS NULL"""
        )[0][0]
        for column in outcomes
    }
    annual_outcome_missing = {
        column: {
            int(yr): missing
            for yr, missing in query(
                f"""SELECT year(crash_date), count(*) FILTER (WHERE {column} IS NULL)
                    FROM read_parquet('{PARQUET}')
                    WHERE crash_date IS NOT NULL AND year(crash_date) IN ({year_sql})
                    GROUP BY 1 ORDER BY 1"""
            )
        }
        for column in outcomes
    }

    facts = [
        ("complete_calendar_years_by_date_extent", ", ".join(map(str, complete_years))),
        ("partial_calendar_years_excluded_by_date_extent", "; ".join(partial_years) or "none"),
        ("rows_with_null_crash_date_unassignable_to_year", date_missing),
        ("rows_with_sentinel_crash_date_0001_1900_or_1970", date_sentinels),
        ("rows_with_date_in_complete_years_before_time_or_outcome_filters", scoped[0]),
        ("rows_with_missing_crash_time_in_complete_years", scoped[1]),
        ("rows_with_crash_time_at_midnight_in_complete_years_valid_midnight_not_assumed_missing", scoped[2]),
        ("rows_in_final_candidate_population_across_complete_years", scoped[3]),
    ]
    for column in outcomes:
        facts.append((f"rows_with_{column}_missing_in_complete_years_only", outcome_missing[column]))
    for yr, rows_with_date, missing_time, midnight, population_rows in year_rows:
        facts.extend(
            [
                (f"{yr}_rows_with_date_in_complete_year", rows_with_date),
                (f"{yr}_rows_with_missing_crash_time", missing_time),
                (f"{yr}_rows_with_crash_time_at_midnight", midnight),
                (f"{yr}_rows_in_final_candidate_population", population_rows),
            ]
        )
        for column in outcomes:
            facts.append(
                (f"{yr}_rows_with_{column}_missing", annual_outcome_missing[column][int(yr)])
            )

    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

    plan["data_check"] = {
        "facts_file": f"check_{plan_id}.csv",
        "meaning_and_decisions": {
            "calendar_coverage": "Boundary years without both January 1 and December 31 in the observed date extent are excluded; complete years are retained. This checks partial boundary years, not possible unobserved gaps within a year.",
            "crash_date": "Null dates cannot be assigned to a year and are excluded; DATE-typed dates have no other impossible values in the selected complete-year population. The explicitly checked 0001/1900/1970 sentinels are reported; no sentinel is treated as a usable date.",
            "crash_time": "Rows with missing times cannot be placed in weekday-hour cells and are excluded. Midnight is a valid hour and is retained rather than treated as missing/default; its count is disclosed.",
            "outcomes": "Rows missing any outcome count used by this framing are excluded, not imputed as zero. Missing counts are reported overall and by year.",
        },
        "changes": "No filter change: use complete calendar years only, exclude missing time and required outcome fields, retain valid midnight observations.",
    }
    (OUT / f"plan_{plan_id}.json").write_text(json.dumps(plan, indent=2) + "\n")
