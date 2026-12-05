import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"


def main():
    con = duckdb.connect()
    con.execute(f"CREATE VIEW crashes AS SELECT crash_date, number_of_persons_injured, number_of_persons_killed FROM read_parquet('{DATA}')")
    for option_id in (1, 2):
        plan = json.loads((OUT / f"plan_{option_id}.json").read_text())
        cols = ["number_of_persons_injured", "number_of_persons_killed"] if option_id == 1 else ["number_of_persons_killed"]
        selected = " AND ".join(f"{c} IS NOT NULL" for c in cols)
        facts = []

        def add(fact, value):
            facts.append((fact, str(value)))

        years = con.execute("""
            SELECT YEAR(crash_date) AS yr, COUNT(*) AS total_rows,
                   MIN(crash_date) AS first_date, MAX(crash_date) AS last_date,
                   COUNT(*) FILTER (WHERE """ + selected + """) AS usable_rows
            FROM crashes WHERE crash_date IS NOT NULL GROUP BY yr ORDER BY yr
        """).fetchall()
        global_dates = con.execute("""
            SELECT COUNT(*) AS n, COUNT(*) FILTER (WHERE crash_date IS NULL) AS missing,
                   COUNT(*) FILTER (WHERE crash_date IN (DATE '1900-01-01', DATE '1970-01-01')) AS sentinel_dates
            FROM crashes
        """).fetchone()
        add("all_file_rows", global_dates[0])
        add("crash_date_missing_rows_all_file", global_dates[1])
        add("crash_date_1900_or_1970_sentinel_rows_all_file", global_dates[2])
        add("years_with_valid_crash_date", ",".join(str(r[0]) for r in years))
        add("first_valid_crash_date", years[0][2] if years else "none")
        add("last_valid_crash_date", years[-1][3] if years else "none")

        for yr, total, first, last, usable in years:
            add(f"{yr}_dated_crash_rows_before_outcome_filter", total)
            add(f"{yr}_population_rows_with_observed_outcomes", usable)
            add(f"{yr}_first_date", first)
            add(f"{yr}_last_date", last)
            add(f"{yr}_partial_year", first.month != 1 or first.day != 1 or last.month != 12 or last.day != 31)
            for col in cols:
                nmiss = con.execute(
                    f"SELECT COUNT(*) FROM crashes WHERE crash_date >= DATE '{yr}-01-01' AND crash_date < DATE '{yr + 1}-01-01' AND {col} IS NULL"
                ).fetchone()[0]
                add(f"{yr}_{col}_missing_rows_before_outcome_filter", nmiss)
            day_groups = con.execute(f"""
                SELECT CASE WHEN DAYOFWEEK(crash_date) IN (0, 6) THEN 'weekend' ELSE 'weekday' END AS day_type,
                       COUNT(*) AS n
                FROM crashes WHERE YEAR(crash_date) = {yr} AND {selected}
                GROUP BY day_type ORDER BY day_type
            """).fetchall()
            for day_type, n in day_groups:
                add(f"{yr}_{day_type}_population_rows", n)

        complete_years = [r for r in years if r[0] not in (2012, 2026)]
        complete_row_changes = [
            (abs(complete_years[i][4] - complete_years[i - 1][4]), complete_years[i - 1][0], complete_years[i][0], complete_years[i - 1][4], complete_years[i][4])
            for i in range(1, len(complete_years))
        ]
        largest_change = max(complete_row_changes) if complete_row_changes else (0, "none", "none", 0, 0)
        add("full_calendar_years_selected_for_final_plan", "2013-2025")
        add("final_years_dated_crash_rows_before_outcome_filter", sum(r[1] for r in complete_years))
        add("final_years_population_rows_with_observed_outcomes", sum(r[4] for r in complete_years))
        add("final_years_rows_excluded_for_missing_required_outcome", sum(r[1] - r[4] for r in complete_years))
        add("largest_adjacent_year_change_in_population_rows", f"{largest_change[1]}-{largest_change[2]}: {largest_change[3]} to {largest_change[4]} ({largest_change[0]} rows)")

        with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["fact", "value"])
            writer.writerows(facts)


if __name__ == "__main__":
    main()
