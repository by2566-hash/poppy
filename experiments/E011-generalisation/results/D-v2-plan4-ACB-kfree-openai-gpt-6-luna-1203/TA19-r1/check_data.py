from pathlib import Path
import csv
import duckdb

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
con = duckdb.connect()
parquet_path = str(ROOT / "data/crashes.parquet").replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, contributing_factor_vehicle_1, number_of_pedestrians_injured, number_of_pedestrians_killed FROM read_parquet('{parquet_path}')")

def save_check(option_id, facts):
    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

def factor_quality(facts, alias, condition):
    col = "contributing_factor_vehicle_1"
    query = f"""
        SELECT
          count(*) FILTER (WHERE {col} IS NULL) AS nulls,
          count(*) FILTER (WHERE {col} IS NOT NULL AND trim({col}) = '') AS blanks,
          count(*) FILTER (WHERE lower(trim({col})) IN
            ('unknown', 'unspecified', 'not specified', 'not reported', 'missing', 'n/a', 'na', 'null')) AS unknown_labels,
          count(*) FILTER (WHERE lower(trim({col})) IN ('unspecified', 'unknown')) AS default_labels
        FROM crashes WHERE {condition}
    """
    nulls, blanks, unknowns, defaults = con.execute(query).fetchone()
    facts.extend([
        (f"{alias}_factor1_null_rows", nulls),
        (f"{alias}_factor1_blank_rows", blanks),
        (f"{alias}_factor1_unknown_or_not_reported_label_rows", unknowns),
        (f"{alias}_factor1_unknown_or_unspecified_default_rows", defaults),
        (f"{alias}_factor1_other_label_validity", "not classifiable from the supplied schema: no allowed-label codebook; retained as reported"),
    ])

date_missing = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
year_bounds = con.execute("""
    SELECT min(year(crash_date)), max(year(crash_date))
    FROM crashes WHERE crash_date IS NOT NULL
""").fetchone()
years = [] if year_bounds[0] is None else list(range(year_bounds[0], year_bounds[1] + 1))
analysis_years = years[1:-1] if len(years) > 2 else years
all_year_rows = con.execute("""
    SELECT year(crash_date) AS yr, count(*) AS rows,
           min(crash_date) AS first_day, max(crash_date) AS last_day
    FROM crashes WHERE crash_date IS NOT NULL
    GROUP BY yr ORDER BY yr
""").fetchall()
by_year = {row[0]: row for row in all_year_rows}

for option_id in (1, 2):
    facts = [("crash_date_missing_rows", date_missing)]
    for yr in years:
        total, first_day, last_day = by_year[yr][1:]
        facts.append((f"year_{yr}_all_rows", total))
        facts.append((f"year_{yr}_first_date", str(first_day)))
        facts.append((f"year_{yr}_last_date", str(last_day)))
        partial = first_day.isoformat() > f"{yr:04d}-01-01" or last_day.isoformat() < f"{yr:04d}-12-31"
        facts.append((f"year_{yr}_partial_calendar_year", str(partial).lower()))

    if option_id == 1:
        first_year, last_year = analysis_years[0], analysis_years[-1]
        facts.extend([
            ("final_analysis_first_year", first_year),
            ("final_analysis_last_year", last_year),
            ("excluded_partial_years", ",".join(map(str, [yr for yr in years if yr not in analysis_years]))),
        ])
        missing_injured, = con.execute("SELECT count(*) FROM crashes WHERE year(crash_date) BETWEEN ? AND ? AND number_of_pedestrians_injured IS NULL", [first_year, last_year]).fetchone()
        missing_killed, = con.execute("SELECT count(*) FROM crashes WHERE year(crash_date) BETWEEN ? AND ? AND number_of_pedestrians_killed IS NULL", [first_year, last_year]).fetchone()
        facts.extend([
            ("pedestrian_injured_missing_rows_before_outcome_filter", missing_injured),
            ("pedestrian_killed_missing_rows_before_outcome_filter", missing_killed),
        ])
        for yr in analysis_years:
            count, = con.execute("""
                SELECT count(*) FROM crashes
                WHERE year(crash_date) = ? AND number_of_pedestrians_injured IS NOT NULL
                  AND number_of_pedestrians_killed IS NOT NULL
            """, [yr]).fetchone()
            facts.append((f"year_{yr}_complete_pedestrian_outcome_rows", count))
        factor_quality(facts, "complete_outcome_population",
            f"year(crash_date) BETWEEN {first_year} AND {last_year} AND number_of_pedestrians_injured IS NOT NULL AND number_of_pedestrians_killed IS NOT NULL")
    else:
        first_year, last_year = analysis_years[0], analysis_years[-1]
        facts.extend([
            ("final_analysis_first_year", first_year),
            ("final_analysis_last_year", last_year),
            ("excluded_partial_years", ",".join(map(str, [yr for yr in years if yr not in analysis_years]))),
        ])
        missing_killed, = con.execute("SELECT count(*) FROM crashes WHERE year(crash_date) BETWEEN ? AND ? AND number_of_pedestrians_killed IS NULL", [first_year, last_year]).fetchone()
        facts.append(("pedestrian_killed_missing_rows_before_fatal_filter", missing_killed))
        for yr in analysis_years:
            count, = con.execute("""
                SELECT count(*) FROM crashes
                WHERE year(crash_date) = ? AND number_of_pedestrians_killed > 0
            """, [yr]).fetchone()
            facts.append((f"year_{yr}_pedestrian_fatal_crash_rows", count))
        factor_quality(facts, "pedestrian_fatal_crash_population",
            f"year(crash_date) BETWEEN {first_year} AND {last_year} AND number_of_pedestrians_killed > 0")
    save_check(option_id, facts)
