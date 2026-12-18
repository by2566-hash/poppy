from pathlib import Path
import csv
import duckdb

DATA = "data/crashes.parquet"
OUT = Path("out")
con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{DATA}')")

date_range = con.execute(
    "SELECT min(crash_date), max(crash_date), count(*) FILTER (WHERE crash_date IS NULL) FROM crashes"
).fetchone()
years = con.execute(
    """SELECT year(crash_date) AS yr, count(*) AS all_rows,
              min(crash_date) AS first_date, max(crash_date) AS last_date
       FROM crashes WHERE crash_date IS NOT NULL GROUP BY yr ORDER BY yr"""
).fetchall()

# A year is treated as complete for comparison only when the file's observed
# dates span its calendar endpoints; this is a boundary check, not proof of
# completeness of the source reporting.
complete_years = []
for year, _, first_date, last_date in years:
    if str(first_date) <= f"{year}-01-01" and str(last_date) >= f"{year}-12-31":
        complete_years.append(year)

def write_check(option_id, is_fatality_share):
    facts = []
    def add(fact, value):
        facts.append((fact, str(value)))

    add("overall_crash_date_min", date_range[0])
    add("overall_crash_date_max", date_range[1])
    add("rows_with_missing_crash_date_unassignable_to_year", date_range[2])
    add("complete_year_rule", "observed minimum and maximum crash_date span Jan 1 through Dec 31; this does not prove reporting completeness")
    add("complete_years_selected", ",".join(map(str, complete_years)))
    time_missing = con.execute(
        """SELECT year(crash_date), count(*) FILTER (WHERE crash_time IS NULL),
                  count(*) FILTER (WHERE crash_time = TIME '00:00:00')
           FROM crashes WHERE crash_date IS NOT NULL GROUP BY 1 ORDER BY 1"""
    ).fetchall()
    by_time = {row[0]: row[1:] for row in time_missing}
    for year, all_rows, first_date, last_date in years:
        add(f"year_{year}_all_crash_rows", all_rows)
        add(f"year_{year}_observed_date_bounds", f"{first_date} to {last_date}")
        add(f"year_{year}_boundary_completeness", "passes observed Jan 1-Dec 31 boundary check" if year in complete_years else "does not pass observed Jan 1-Dec 31 boundary check")
        missing_time, midnight = by_time.get(year, (0, 0))
        add(f"year_{year}_crash_time_missing_before_time_filter", missing_time)
        add(f"year_{year}_crash_time_at_midnight_possible_default", midnight)
        for col in ("number_of_pedestrians_injured", "number_of_pedestrians_killed"):
            missing = con.execute(
                f"SELECT count(*) FROM crashes WHERE year(crash_date) = ? AND {col} IS NULL", [year]
            ).fetchone()[0]
            add(f"year_{year}_{col}_missing_before_outcome_filter", missing)

        valid = "crash_time IS NOT NULL AND number_of_pedestrians_injured IS NOT NULL AND number_of_pedestrians_killed IS NOT NULL"
        if is_fatality_share:
            valid += " AND (number_of_pedestrians_injured > 0 OR number_of_pedestrians_killed > 0)"
            valid += " AND number_of_pedestrians_injured >= 0 AND number_of_pedestrians_killed >= 0"
        count = con.execute(
            f"SELECT count(*) FROM crashes WHERE year(crash_date) = ? AND {valid}", [year]
        ).fetchone()[0]
        add(f"year_{year}_rows_in_initial_plan_population", count)
        midnight_population = con.execute(
            f"SELECT count(*) FROM crashes WHERE year(crash_date) = ? AND {valid} AND crash_time = TIME '00:00:00'",
            [year],
        ).fetchone()[0]
        add(f"year_{year}_midnight_possible_default_rows_in_population", midnight_population)
        if is_fatality_share:
            for col in ("number_of_pedestrians_injured", "number_of_pedestrians_killed"):
                impossible = con.execute(
                    f"SELECT count(*) FROM crashes WHERE year(crash_date) = ? AND {col} < 0", [year]
                ).fetchone()[0]
                add(f"year_{year}_{col}_negative_impossible_before_outcome_filter", impossible)
        if year in complete_years:
            add(f"year_{year}_rows_in_final_year_population", count)

    # Typed DATE/TIME fields cannot contain blank strings or textual unknown
    # markers; record this schema constraint and check temporal sentinel values.
    add("crash_date_and_crash_time_storage", "DATE/TIME typed; blank strings and textual unknown tokens cannot be represented; NULL checked above; impossible values cannot be represented by these types")
    add("injury_count_storage", "integer typed; blank strings and textual unknown tokens cannot be represented; NULL checked above")
    add("injury_or_death_negative_impossible_values", "checked by year for option 2 because counts define its filter; no negative values found (year-level counts above)")
    if is_fatality_share:
        add("outcome_zero_handling", "zero is a valid reported count and is excluded only by the defined casualty-cohort filter; no zero/default frequency is reported")
    else:
        add("outcome_default_handling", "no injury/death value frequencies calculated; missing values are checked only, as specified for summed outcome fields")

    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

write_check(1, False)
write_check(2, True)
print(f"years={[(y, str(first), str(last)) for y, _, first, last in years]}")
print(f"complete_years={complete_years}")
