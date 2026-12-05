from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
OUTCOME_COLUMNS = ["number_of_persons_injured", "number_of_persons_killed"]
DEFAULT_DATES = ["0001-01-01", "1900-01-01", "1970-01-01"]


def check(option_id: int) -> None:
    con = duckdb.connect()
    data_path = str(DATA).replace("'", "''")
    con.execute(f"CREATE VIEW crashes AS SELECT crash_date, number_of_persons_injured, number_of_persons_killed FROM read_parquet('{data_path}')")
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": value})

    coverage = con.execute(
        """
        SELECT year(crash_date) AS yr, count(*) AS rows,
               min(crash_date) AS first_date, max(crash_date) AS last_date
        FROM crashes WHERE crash_date IS NOT NULL
        GROUP BY yr ORDER BY yr
        """
    ).fetchdf()
    missing_date = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
    add("rows_missing_crash_date", int(missing_date))
    for date in DEFAULT_DATES:
        n = con.execute("SELECT count(*) FROM crashes WHERE crash_date = ?::DATE", [date]).fetchone()[0]
        add(f"crash_date_default_{date}", int(n))

    all_years = [int(y) for y in coverage["yr"].tolist()]
    partial = []
    first_year = all_years[0] if all_years else None
    last_year = all_years[-1] if all_years else None
    file_first = str(coverage.iloc[0]["first_date"]) if len(coverage) else ""
    file_last = str(coverage.iloc[-1]["last_date"]) if len(coverage) else ""
    if first_year is not None and file_first > f"{first_year:04d}-01-01":
        partial.append(first_year)
    if last_year is not None and file_last < f"{last_year:04d}-12-31" and last_year not in partial:
        partial.append(last_year)
    add("file_first_observed_crash_date", file_first or "none")
    add("file_last_observed_crash_date", file_last or "none")
    for row in coverage.itertuples(index=False):
        year = int(row.yr)
        first = str(row.first_date)
        last = str(row.last_date)
        is_partial = year in partial
        add(f"year_{year}_rows_with_date", int(row.rows))
        add(f"year_{year}_first_observed_date", first)
        add(f"year_{year}_last_observed_date", last)
        add(f"year_{year}_appears_partial_by_observed_date_extrema", str(is_partial).lower())
        result = con.execute(
            """
            SELECT count(*) FILTER (WHERE number_of_persons_injured IS NULL) AS missing_injured,
                   count(*) FILTER (WHERE number_of_persons_killed IS NULL) AS missing_killed,
                   count(*) FILTER (WHERE number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL) AS missing_either
            FROM crashes WHERE year(crash_date) = ?
            """,
            [year],
        ).fetchone()
        add(f"year_{year}_rows_missing_number_of_persons_injured", int(result[0]))
        add(f"year_{year}_rows_missing_number_of_persons_killed", int(result[1]))
        add(f"year_{year}_rows_missing_either_seriousness_field", int(result[2]))
        add(f"year_{year}_rows_eligible_for_seriousness_classification", int(row.rows - result[2]))

    complete_years = [y for y in all_years if y not in partial]
    add("years_in_file", ",".join(map(str, all_years)))
    add("years_appearing_partial_by_observed_date_extrema", ",".join(map(str, partial)) or "none")
    add("years_selected_as_complete_for_final_plan", ",".join(map(str, complete_years)) or "none")

    if complete_years:
        year_list = ",".join(map(str, complete_years))
        selected = con.execute(
            f"""
            SELECT count(*) AS rows_with_date,
                   count(*) FILTER (WHERE number_of_persons_injured IS NULL) AS missing_injured,
                   count(*) FILTER (WHERE number_of_persons_killed IS NULL) AS missing_killed,
                   count(*) FILTER (WHERE number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL) AS missing_either
            FROM crashes WHERE year(crash_date) IN ({year_list})
            """
        ).fetchone()
        add("selected_years_rows_with_valid_crash_date", int(selected[0]))
        add("selected_years_rows_missing_number_of_persons_injured", int(selected[1]))
        add("selected_years_rows_missing_number_of_persons_killed", int(selected[2]))
        add("selected_years_rows_missing_either_seriousness_field", int(selected[3]))
        add("selected_years_rows_eligible_for_seriousness_classification", int(selected[0] - selected[3]))
    else:
        add("selected_years_rows_with_valid_crash_date", 0)
        add("selected_years_rows_missing_either_seriousness_field", 0)
        add("selected_years_rows_eligible_for_seriousness_classification", 0)

    pd.DataFrame(facts).to_csv(OUT / f"check_{option_id}.csv", index=False)
    con.close()


for option in (1, 2):
    check(option)
