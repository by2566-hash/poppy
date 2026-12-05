import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = (ROOT / "data" / "crashes.parquet").as_posix()
con = duckdb.connect()
con.execute(
    "CREATE VIEW crashes AS SELECT crash_date, crash_time, number_of_pedestrians_injured, number_of_pedestrians_killed "
    f"FROM read_parquet('{DATA.replace(chr(39), chr(39) * 2)}')"
)

years = con.execute(
    "SELECT DISTINCT year(crash_date) AS year FROM crashes WHERE crash_date IS NOT NULL ORDER BY year"
).fetchall()
years = [row[0] for row in years]
facts = []


def add(fact, value):
    facts.append((fact, str(value)))


total_dated = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL").fetchone()[0]
add("rows_with_nonnull_crash_date_in_any_year", total_dated)
add("rows_with_null_crash_date_in_file", con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0])
add(
    "rows_with_default_crash_date_1900_or_1970",
    con.execute("SELECT count(*) FROM crashes WHERE crash_date IN (DATE '1900-01-01', DATE '1970-01-01')").fetchone()[0],
)

for year in years:
    first, last, rows = con.execute(
        "SELECT min(crash_date), max(crash_date), count(*) FROM crashes WHERE year(crash_date) = ?", [year]
    ).fetchone()
    first_text, last_text = first.isoformat(), last.isoformat()
    partial = first_text != f"{year}-01-01" or last_text != f"{year}-12-31"
    add(f"year_{year}_coverage_min_date_max_date", f"{first_text} to {last_text}")
    add(f"year_{year}_partial_by_observed_date_range", "yes" if partial else "no")
    add(f"year_{year}_rows_with_nonnull_crash_date", rows)
    add(
        f"year_{year}_rows_with_nonnull_time_and_nonmissing_pedestrian_outcomes",
        con.execute(
            """SELECT count(*) FROM crashes
               WHERE year(crash_date) = ? AND crash_time IS NOT NULL
                 AND number_of_pedestrians_injured IS NOT NULL
                 AND number_of_pedestrians_killed IS NOT NULL""",
            [year],
        ).fetchone()[0],
    )
    add(
        f"year_{year}_rows_with_null_time_before_time_filter",
        con.execute("SELECT count(*) FROM crashes WHERE year(crash_date) = ? AND crash_time IS NULL", [year]).fetchone()[0],
    )
    add(
        f"year_{year}_rows_with_midnight_time_default_candidate_before_time_filter",
        con.execute("SELECT count(*) FROM crashes WHERE year(crash_date) = ? AND crash_time = TIME '00:00:00'", [year]).fetchone()[0],
    )
    for column in ("number_of_pedestrians_injured", "number_of_pedestrians_killed"):
        add(
            f"year_{year}_rows_missing_{column}_after_nonnull_time_filter",
            con.execute(
                f"SELECT count(*) FROM crashes WHERE year(crash_date) = ? AND crash_time IS NOT NULL AND {column} IS NULL",
                [year],
            ).fetchone()[0],
        )

add("years_in_file", ", ".join(map(str, years)))
for year in years:
    for condition_name, condition in (
        ("null_time", "crash_time IS NULL"),
        ("midnight_time_default_candidate", "crash_time = TIME '00:00:00'"),
        ("invalid_time_range", "(hour(crash_time) < 0 OR hour(crash_time) > 23 OR minute(crash_time) > 59 OR second(crash_time) > 59)"),
    ):
        add(
            f"year_{year}_{condition_name}_rows",
            con.execute(f"SELECT count(*) FROM crashes WHERE year(crash_date) = ? AND {condition}", [year]).fetchone()[0],
        )

for plan_id in (1, 2, 3):
    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

print(json.dumps({"years": years, "facts_written_per_plan": len(facts)}))
