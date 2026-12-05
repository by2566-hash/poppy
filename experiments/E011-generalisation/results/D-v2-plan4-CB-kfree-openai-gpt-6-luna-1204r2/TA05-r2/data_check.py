import csv
from pathlib import Path

import duckdb


DATA = Path("data/crashes.parquet")
OUT = Path("out")
TYPE = "vehicle_type_code1"
INJURED = "number_of_persons_injured"
KILLED = "number_of_persons_killed"
YEARS = list(range(2013, 2026))
PARTIAL_YEARS_TO_DOCUMENT = (2012, 2026)

con = duckdb.connect()
data_path = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{data_path}')")


def group_expr(column=TYPE):
    x = f"lower(trim(coalesce({column}, '')))"
    return f"""CASE
        WHEN regexp_matches({x}, 'suv|sport[ -]?utility') THEN 'SUV'
        WHEN regexp_matches({x}, 'sedan|passenger[ -]?vehicle') THEN 'Regular car'
        ELSE 'Other or unknown'
    END"""


def add(facts, fact, value):
    facts.append((fact, str(value)))


year_clause = ",".join(map(str, YEARS))
year_filter = f"year(crash_date) IN ({year_clause})"
group = group_expr()
eligible = f"{year_filter} AND ({group}) IN ('SUV','Regular car')"

for file_id in (1, 2):
    facts = []
    add(facts, "final_plan_years", f"{YEARS[0]}–{YEARS[-1]}")
    add(facts, "all_crash_rows_in_plan_years", con.execute(
        f"SELECT count(*) FROM crashes WHERE {year_filter}"
    ).fetchone()[0])

    # Confirm and document the two incomplete edge years, which are excluded.
    for yr in PARTIAL_YEARS_TO_DOCUMENT:
        coverage = con.execute(
            """SELECT count(*), min(crash_date), max(crash_date)
               FROM crashes WHERE year(crash_date)=?""", [yr]
        ).fetchone()
        add(facts, f"excluded_partial_year_{yr}_all_crashes_and_coverage",
            f"{coverage[0]} rows; {coverage[1]} through {coverage[2]}")
        partial_selected = con.execute(
            f"SELECT count(*) FROM crashes WHERE year(crash_date)=? AND ({group}) IN ('SUV','Regular car')",
            [yr],
        ).fetchone()[0]
        add(facts, f"excluded_partial_year_{yr}_target_group_rows", partial_selected)

    type_checks = con.execute(
        f"""SELECT
          count(*) FILTER (WHERE {TYPE} IS NULL),
          count(*) FILTER (WHERE {TYPE} IS NOT NULL AND trim({TYPE}) = ''),
          count(*) FILTER (WHERE lower(trim(coalesce({TYPE}, ''))) LIKE 'unk%'
             OR lower(trim(coalesce({TYPE}, ''))) IN
                ('unknown','unspecified','not known','not reported','n/a','na','null','none','-','0','.')),
          count(*) FILTER (WHERE ({group})='SUV'),
          count(*) FILTER (WHERE ({group})='Regular car'),
          count(*) FILTER (WHERE ({group})='Other or unknown')
          FROM crashes WHERE {year_filter}"""
    ).fetchone()
    for key, value in zip(
        ["vehicle_type_code1_null_rows_before_filter", "vehicle_type_code1_blank_rows_before_filter",
         "vehicle_type_code1_unknown_or_default_rows_before_filter",
         "SUV_code1_rows_before_outcome_filter", "regular_car_code1_rows_before_outcome_filter",
         "other_or_unknown_code1_rows_before_filter"], type_checks
    ):
        add(facts, key, value)
    add(facts, "vehicle_type_code1_impossible_values",
        "No authoritative valid-code list is present; values not matching the stated SUV/car rules are excluded as other or unknown.")

    counts = con.execute(
        f"""SELECT ({group}) AS vehicle_group, count(*) AS n,
                   count(*) FILTER (WHERE {INJURED} IS NULL) AS injured_missing,
                   count(*) FILTER (WHERE {KILLED} IS NULL) AS killed_missing,
                   count(*) FILTER (WHERE {INJURED} IS NULL OR {KILLED} IS NULL) AS either_missing
            FROM crashes WHERE {eligible} GROUP BY vehicle_group ORDER BY vehicle_group"""
    ).fetchall()
    group_n = {}
    total = 0
    for vehicle_group, n, injured_missing, killed_missing, either_missing in counts:
        group_n[vehicle_group] = int(n)
        total += int(n)
        add(facts, f"selected_rows_before_outcome_missing_filter::{vehicle_group}", n)
        add(facts, f"{INJURED}_missing_rows::{vehicle_group}", injured_missing)
        add(facts, f"{KILLED}_missing_rows::{vehicle_group}", killed_missing)
        add(facts, f"either_outcome_column_missing_rows::{vehicle_group}", either_missing)
    add(facts, "selected_target_group_rows_before_outcome_missing_filter_total", total)

    for yr in YEARS:
        yearly = con.execute(
            f"""SELECT ({group}) AS vehicle_group, count(*) AS n,
                    count(*) FILTER (WHERE {INJURED} IS NULL OR {KILLED} IS NULL) AS missing_outcome
                FROM crashes WHERE {eligible} AND year(crash_date)=?
                GROUP BY vehicle_group ORDER BY vehicle_group""", [yr]
        ).fetchall()
        per_group = dict((g, (int(n), int(missing))) for g, n, missing in yearly)
        for vehicle_group in ("SUV", "Regular car"):
            n, missing = per_group.get(vehicle_group, (0, 0))
            add(facts, f"selected_rows_{yr}::{vehicle_group}", n)
            add(facts, f"selected_rows_missing_outcome_{yr}::{vehicle_group}", missing)
        add(facts, f"selected_rows_{yr}::total", sum(n for n, _ in per_group.values()))

    with (OUT / f"check_{file_id}.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

print(f"Checked final complete-year period {YEARS[0]}–{YEARS[-1]} for both framings")
