import csv
from pathlib import Path

import duckdb


DATA = "data/crashes.parquet"
OUT = Path("out")
OUTCOME_COLUMNS = {
    1: "number_of_persons_injured",
    2: "number_of_persons_killed",
    3: "number_of_persons_injured",
}

con = duckdb.connect()
minimum, maximum = con.execute(
    f"SELECT MIN(crash_date), MAX(crash_date) FROM read_parquet('{DATA}')"
).fetchone()
first_year, last_year = minimum.year, maximum.year
complete_years = list(range(first_year + 1, last_year))

for option_id, outcome in OUTCOME_COLUMNS.items():
    annual = con.execute(
        f"""
        SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
               COUNT(*) AS dated_crash_rows,
               COUNT(*) FILTER (WHERE {outcome} IS NULL) AS outcome_missing,
               COUNT(*) FILTER (WHERE {outcome} IS NOT NULL) AS population_rows
        FROM read_parquet('{DATA}')
        WHERE crash_date IS NOT NULL
        GROUP BY year
        ORDER BY year
        """
    ).fetchall()
    complete_annual = [row for row in annual if row[0] in complete_years]
    null_dates = con.execute(
        f"SELECT COUNT(*) FROM read_parquet('{DATA}') WHERE crash_date IS NULL"
    ).fetchone()[0]

    facts = [
        ("coverage_minimum_date", minimum.isoformat()),
        ("coverage_maximum_date", maximum.isoformat()),
        ("partial_boundary_years", f"{first_year} (starts {minimum.isoformat()}); {last_year} (ends {maximum.isoformat()})"),
        ("complete_calendar_years_used", ",".join(map(str, complete_years))),
        ("crash_date_missing_rows_in_file", null_dates),
        ("crash_date_missing_rows_in_population", 0),
        ("season_group_missing_or_impossible_rows_in_population", 0),
        ("outcome_column_checked", outcome),
    ]
    for year, dated_rows, missing, population_rows in annual:
        facts.extend(
            [
                (f"{year}_dated_crash_rows_before_outcome_filter", dated_rows),
                (f"{year}_{outcome}_missing_rows_before_outcome_filter", missing),
            ]
        )
        if year in complete_years:
            facts.append((f"{year}_population_rows_after_outcome_filter", population_rows))
    facts.extend(
        [
            ("complete_years_dated_crash_rows_before_outcome_filter", sum(row[1] for row in complete_annual)),
            ("complete_years_outcome_missing_rows_excluded", sum(row[2] for row in complete_annual)),
            ("complete_years_population_rows_after_outcome_filter", sum(row[3] for row in complete_annual)),
        ]
    )
    if option_id == 3:
        changes = [
            (abs(complete_annual[i][3] - complete_annual[i - 1][3]), complete_annual[i - 1][0], complete_annual[i][0], complete_annual[i][3] - complete_annual[i - 1][3])
            for i in range(1, len(complete_annual))
        ]
        magnitude, earlier, later, change = max(changes)
        facts.append(
            ("largest_absolute_neighboring_year_population_row_change", f"{earlier}-{later}: {change:+,} rows (absolute change {magnitude:,})")
        )

    with (OUT / f"check_{option_id}.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
