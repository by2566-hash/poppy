import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
OUTCOMES = [
    "number_of_motorist_injured",
    "number_of_motorist_killed",
]


def write_facts(path, facts):
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows({"fact": key, "value": value} for key, value in facts)


con = duckdb.connect()
parquet = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, borough, {', '.join(OUTCOMES)} FROM read_parquet('{parquet}')")

# Coverage uses only crash_date. These facts identify represented years and
# boundary years that do not span the full calendar year.
coverage = con.execute(
    """
    SELECT year(crash_date) AS yr, min(crash_date) AS first_date,
           max(crash_date) AS last_date, count(*) AS dated_rows
    FROM crashes WHERE crash_date IS NOT NULL
    GROUP BY yr ORDER BY yr
    """
).fetchall()
null_dates = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]

facts = []
facts.append(("coverage.null_crash_date_rows", null_dates))
for yr, first_date, last_date, dated_rows in coverage:
    partial = first_date.strftime("%Y-%m-%d") != f"{yr}-01-01" or last_date.strftime("%Y-%m-%d") != f"{yr}-12-31"
    facts.extend([
        (f"coverage.{yr}.first_date", first_date),
        (f"coverage.{yr}.last_date", last_date),
        (f"coverage.{yr}.dated_source_rows", dated_rows),
        (f"coverage.{yr}.partial_calendar_year", str(partial).lower()),
    ])

years = [row[0] for row in coverage]
if years:
    for yr in years:
        row = con.execute(
            """
            SELECT
              count(*) FILTER (WHERE lower(trim(borough)) IN ('bronx', 'manhattan')) AS candidate_rows,
              count(*) FILTER (WHERE lower(trim(borough)) IN ('bronx', 'manhattan') AND number_of_motorist_injured IS NULL) AS missing_injured,
              count(*) FILTER (WHERE lower(trim(borough)) IN ('bronx', 'manhattan') AND number_of_motorist_killed IS NULL) AS missing_killed,
              count(*) FILTER (WHERE lower(trim(borough)) IN ('bronx', 'manhattan') AND (number_of_motorist_injured IS NULL OR number_of_motorist_killed IS NULL)) AS missing_either,
              count(*) FILTER (WHERE lower(trim(borough)) IN ('bronx', 'manhattan') AND number_of_motorist_injured IS NOT NULL AND number_of_motorist_killed IS NOT NULL) AS eligible_rows,
              count(*) FILTER (WHERE borough IS NULL OR trim(borough) = '' OR lower(trim(borough)) IN ('unknown', 'unspecified', 'n/a', 'na', 'none', 'null')) AS missing_or_unknown_borough,
              count(*) FILTER (WHERE borough IS NOT NULL AND trim(borough) <> '' AND lower(trim(borough)) NOT IN ('unknown', 'unspecified', 'n/a', 'na', 'none', 'null', 'bronx', 'manhattan', 'brooklyn', 'queens', 'staten island')) AS impossible_borough
            FROM crashes WHERE year(crash_date) = ?
            """,
            [yr],
        ).fetchone()
        names = [
            "candidate_rows", "missing_number_of_motorist_injured",
            "missing_number_of_motorist_killed", "missing_either_motorist_outcome",
            "eligible_rows", "source_rows_missing_or_unknown_borough",
            "source_rows_impossible_borough",
        ]
        for name, value in zip(names, row):
            facts.append((f"year.{yr}.{name}", value))
        # District grouping check, on candidate population only.
        for borough in ("Bronx", "Manhattan"):
            b_row = con.execute(
                """
                SELECT count(*) FROM crashes
                WHERE year(crash_date) = ? AND lower(trim(borough)) = lower(?)
                """,
                [yr, borough],
            ).fetchone()[0]
            facts.append((f"year.{yr}.borough.{borough}.candidate_rows", b_row))
            for column in OUTCOMES:
                missing = con.execute(
                    f"SELECT count(*) FROM crashes WHERE year(crash_date) = ? AND lower(trim(borough)) = lower(?) AND {column} IS NULL",
                    [yr, borough],
                ).fetchone()[0]
                facts.append((f"year.{yr}.borough.{borough}.missing_{column}", missing))
            eligible = con.execute(
                """
                SELECT count(*) FROM crashes WHERE year(crash_date) = ? AND lower(trim(borough)) = lower(?)
                  AND number_of_motorist_injured IS NOT NULL AND number_of_motorist_killed IS NOT NULL
                """,
                [yr, borough],
            ).fetchone()[0]
            facts.append((f"year.{yr}.borough.{borough}.eligible_rows", eligible))

for plan_id in (1, 2):
    plan_facts = list(facts)
    fact_map = dict(plan_facts)
    full_years = range(2013, 2026)
    all_rows = sum(int(fact_map[f"coverage.{yr}.dated_source_rows"]) for yr in full_years)
    unknown_rows = sum(int(fact_map[f"year.{yr}.source_rows_missing_or_unknown_borough"]) for yr in full_years)
    plan_facts.extend([
        ("final_period.source_rows", all_rows),
        ("final_period.source_rows_missing_or_unknown_borough", unknown_rows),
        ("final_period.share_missing_or_unknown_borough", f"{unknown_rows / all_rows:.6f}"),
        ("final_period.partial_2012_bronx_manhattan_candidate_rows", fact_map["year.2012.candidate_rows"]),
        ("final_period.partial_2026_bronx_manhattan_candidate_rows", fact_map["year.2026.candidate_rows"]),
    ])
    denominator_changes = []
    for borough in ("Bronx", "Manhattan"):
        year_values = [
            (yr, int(fact_map[f"year.{yr}.borough.{borough}.eligible_rows"]))
            for yr in full_years
        ]
        for (previous_year, previous_count), (next_year, next_count) in zip(year_values, year_values[1:]):
            denominator_changes.append((abs(next_count - previous_count), previous_year, next_year, borough, previous_count, next_count))
    largest = max(denominator_changes)
    plan_facts.extend([
        ("final_period.largest_adjacent_denominator_change_rows", largest[0]),
        ("final_period.largest_adjacent_denominator_change_borough", largest[3]),
        ("final_period.largest_adjacent_denominator_change_years", f"{largest[1]}-{largest[2]}"),
        ("final_period.largest_adjacent_denominator_before_after_rows", f"{largest[4]}-{largest[5]}"),
    ])
    write_facts(OUT / f"check_{plan_id}.csv", plan_facts)
