import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent
YEARS = range(2013, 2026)

plans = {
    1: ["number_of_pedestrians_killed"],
    2: ["number_of_pedestrians_killed", "number_of_pedestrians_injured"],
    3: ["number_of_pedestrians_killed", "number_of_persons_killed"],
}
con = duckdb.connect()
con.read_parquet(str(DATA)).create_view("crashes")

for option_id, outcome_columns in plans.items():
    quoted_cols = ", ".join(f'"{column}"' for column in outcome_columns)
    population = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
    per_year = con.execute(
        f"""SELECT year(crash_date) AS yr, count(*) AS rows,
                   min(crash_date) AS first_date, max(crash_date) AS last_date,
                   {', '.join(f'countif("{c}" IS NULL) AS "missing_{c}"' for c in outcome_columns)},
                   countif({' OR '.join(f'"{c}" IS NULL' for c in outcome_columns)}) AS missing_any_outcome
            FROM crashes WHERE {population}
            GROUP BY yr ORDER BY yr"""
    ).fetchall()
    all_null_dates = con.execute(
        "SELECT countif(crash_date IS NULL) FROM crashes"
    ).fetchone()[0]
    facts = []
    row_total = sum(row[1] for row in per_year)
    facts.append(("dated_crash_rows_2013_2025", row_total))
    facts.append(("crash_date_missing_rows_in_file_unassignable_to_year", all_null_dates))

    years_present = {row[0] for row in per_year}
    for year in YEARS:
        row = next((r for r in per_year if r[0] == year), None)
        count = 0 if row is None else row[1]
        facts.append((f"rows_{year}", count))
        for col_index, column in enumerate(outcome_columns, start=4):
            missing_count = 0 if row is None else row[col_index]
            facts.append((f"missing_{column}_rows_{year}", missing_count))
        missing_any = 0 if row is None else row[4 + len(outcome_columns)]
        facts.append((f"rows_missing_any_required_outcome_{year}", missing_any))
        if row is None:
            facts.append((f"date_coverage_{year}", "no rows"))
        else:
            first_date, last_date = row[2], row[3]
            partial = first_date.month != 1 or first_date.day != 1 or last_date.month != 12 or last_date.day != 31
            coverage = "partial" if partial else "full calendar year"
            facts.append((f"date_coverage_{year}", f"{coverage}; {first_date} through {last_date}"))

    for column in outcome_columns:
        total_missing = sum(row[4 + outcome_columns.index(column)] for row in per_year)
        facts.append((f"missing_{column}_rows_2013_2025", total_missing))
    if option_id == 3:
        for year in YEARS:
            row = next((r for r in per_year if r[0] == year), None)
            complete_rows = 0 if row is None else row[1] - row[4 + len(outcome_columns)]
            facts.append((f"complete_required_outcome_rows_{year}", complete_rows))
        complete_total = sum(
            row[1] - row[4 + len(outcome_columns)] for row in per_year
        )
        facts.append(("complete_required_outcome_rows_2013_2025", complete_total))
    facts.append(("years_with_rows", ",".join(str(y) for y in sorted(years_present))))
    path = OUT / f"check_{option_id}.csv"
    with path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

con.close()
