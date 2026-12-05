import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
DATA = str(ROOT / "data" / "crashes.parquet")
OUT = Path(__file__).resolve().parent

con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{DATA}')")

plans = {
    1: ["number_of_persons_injured", "number_of_persons_killed"],
    2: ["number_of_persons_killed"],
    3: ["number_of_persons_injured", "number_of_persons_killed"],
}

year_stats = con.execute(
    """
    SELECT year(crash_date) AS yr, count(*) AS rows,
           min(crash_date) AS first_date, max(crash_date) AS last_date
    FROM crashes
    WHERE crash_date IS NOT NULL
    GROUP BY year(crash_date)
    ORDER BY yr
    """
).fetchall()
null_dates = con.execute(
    "SELECT count(*) FROM crashes WHERE crash_date IS NULL"
).fetchone()[0]
invalid_dates = con.execute(
    "SELECT count(*) FROM crashes WHERE crash_date < DATE '1900-01-01'"
).fetchone()[0]
date_default_candidates = ["0001-01-01", "1900-01-01", "1970-01-01", "2000-01-01"]

for framing_id, outcome_cols in plans.items():
    facts = []
    add = lambda fact, value: facts.append((fact, value))
    add("population_rows_all_years_before_outcome_filter", sum(row[1] for row in year_stats))
    add("rows_with_missing_crash_date_no_calendar_year", null_dates)
    add("crash_date_rows_before_1900_treated_as_impossible", invalid_dates)
    for default_date in date_default_candidates:
        count = con.execute(
            f"SELECT count(*) FROM crashes WHERE crash_date = DATE '{default_date}'"
        ).fetchone()[0]
        add(f"crash_date_exact_default_candidate_{default_date}", count)

    for yr, count, first_date, last_date in year_stats:
        add(f"population_rows_year_{yr}_before_outcome_filter", count)
        add(f"date_span_year_{yr}", f"{first_date} through {last_date}")
        if yr == year_stats[0][0] or yr == year_stats[-1][0]:
            expected_start = f"{yr}-01-01"
            expected_end = f"{yr}-12-31"
            status = "date span does not reach both calendar boundaries"
            if str(first_date) == expected_start and str(last_date) == expected_end:
                status = "date span reaches both calendar boundaries; completeness is not independently verifiable"
            add(f"boundary_year_coverage_{yr}", status)

    for col in outcome_cols:
        expr = f'"{col}"'
        all_missing = con.execute(
            f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND ({expr} IS NULL OR {expr} < 0)"
        ).fetchone()[0]
        add(f"missing_or_impossible_{col}_all_years", all_missing)
        yearly = con.execute(
            f"""
            SELECT year(crash_date) AS yr,
                   count(*) FILTER (WHERE {expr} IS NULL OR {expr} < 0) AS missing_or_impossible
            FROM crashes
            WHERE crash_date IS NOT NULL
            GROUP BY year(crash_date)
            ORDER BY yr
            """
        ).fetchall()
        for yr, missing in yearly:
            add(f"missing_or_impossible_{col}_year_{yr}", missing)

    # The boundary-year review supports like-for-like calendar-year charts for 2013–2025.
    final_years = [yr for yr, *_ in year_stats if 2013 <= yr <= 2025]
    eligibility = []
    for yr in final_years:
        conditions = " AND ".join(
            f'"{col}" IS NOT NULL AND "{col}" >= 0' for col in outcome_cols
        )
        eligible = con.execute(
            f"SELECT count(*) FROM crashes WHERE year(crash_date) = {yr} AND ({conditions})"
        ).fetchone()[0]
        base = next(count for year_value, count, *_ in year_stats if year_value == yr)
        eligibility.append((yr, base, eligible))
        add(f"eligible_population_rows_year_{yr}_after_outcome_filter", eligible)
        add(f"rows_excluded_for_missing_or_impossible_outcome_year_{yr}", base - eligible)
    add("eligible_population_rows_2013_2025_after_outcome_filter", sum(row[2] for row in eligibility))
    add("rows_excluded_for_missing_or_impossible_outcome_2013_2025", sum(row[1] - row[2] for row in eligibility))
    if len(eligibility) > 1:
        changes = [
            (abs(current[2] - previous[2]), previous[0], current[0], current[2] - previous[2])
            for previous, current in zip(eligibility, eligibility[1:])
        ]
        largest = max(changes)
        add(
            "largest_absolute_neighboring_year_eligible_row_change_2013_2025",
            f"{largest[1]} to {largest[2]}: {largest[3]:+d} rows (absolute change {largest[0]})",
        )

    with (OUT / f"check_{framing_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

print(f"Checked {len(year_stats)} calendar years; output check_1.csv through check_3.csv")
