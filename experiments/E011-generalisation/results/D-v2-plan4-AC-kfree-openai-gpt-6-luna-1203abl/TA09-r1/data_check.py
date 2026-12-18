import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
SLOTS = [f"vehicle_type_code{i}" for i in range(1, 6)]
PLACEHOLDERS = ["unknown", "unspecified", "not reported", "n/a", "na", "null", "none", "no data", "-"]
placeholder_sql = ", ".join("'" + value.replace("'", "''") + "'" for value in PLACEHOLDERS)

def usable(column):
    return (
        f"{column} IS NOT NULL AND TRIM({column}) <> '' "
        f"AND LOWER(TRIM({column})) NOT IN ({placeholder_sql}) AND TRIM({column}) <> '0'"
    )

conn = duckdb.connect()
conn.execute("SET threads=4")
conn.execute("CREATE VIEW crashes AS SELECT crash_date, " + ", ".join(SLOTS) + f" FROM '{DATA.as_posix()}'")
usable_count = " + ".join(f"CASE WHEN {usable(slot)} THEN 1 ELSE 0 END" for slot in SLOTS)
yearly = conn.execute(
    f"""
    SELECT YEAR(crash_date) AS year, COUNT(*) AS all_rows,
           COUNT(*) FILTER (WHERE ({usable_count}) >= 1) AS eligible_rows,
           MIN(crash_date) AS first_date, MAX(crash_date) AS last_date
    FROM crashes WHERE crash_date IS NOT NULL
    GROUP BY YEAR(crash_date) ORDER BY year
    """
).fetchall()
missing_dates = conn.execute("SELECT COUNT(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
checks = {}

for option_id in (1, 2):
    facts = []
    years = [row[0] for row in yearly]
    facts.append(("final_plan_calendar_years", "2013-2025 (complete observed calendar years)"))
    facts.append(("rows_with_missing_crash_date_year_excluded", int(missing_dates)))
    facts.append(("partial_endpoint_years_excluded_after_initial_check", "2012: observed 2012-07-01 through 2012-12-31; 2026: observed 2026-01-01 through 2026-06-11"))
    first_year, last_year = yearly[0][0], yearly[-1][0]
    partial = []
    for year, all_rows, eligible_rows, first_date, last_date in yearly:
        if year < 2013 or year > 2025:
            continue
        start_ok = first_date.isoformat() == f"{year}-01-01"
        end_ok = last_date.isoformat() == f"{year}-12-31"
        if (year == first_year and not start_ok) or (year == last_year and not end_ok):
            partial.append(f"{year}: observed {first_date} through {last_date}; "
                           f"{'starts after Jan 1' if not start_ok else 'starts Jan 1'}, "
                           f"{'ends before Dec 31' if not end_ok else 'ends Dec 31'}")
        population_rows = eligible_rows if option_id == 1 else all_rows
        facts.append((f"rows_in_plan_population_year_{year}", int(population_rows)))
        if option_id == 1:
            facts.append((f"rows_without_usable_vehicle_code_excluded_year_{year}", int(all_rows - eligible_rows)))
        else:
            facts.append((f"rows_with_zero_usable_vehicle_code_not_qualifiable_year_{year}", int(all_rows - eligible_rows)))
    facts.append(("partial_endpoint_years_observed_date_coverage", "; ".join(partial) if partial else "No endpoint year fails the Jan 1/Dec 31 observed-date coverage check"))

    for slot in SLOTS:
        # These quality checks are made before the vehicle-code eligibility filter.
        expr = usable(slot)
        measures = conn.execute(
            f"""
            SELECT COUNT(*) AS rows,
                   COUNT(*) FILTER (WHERE {slot} IS NULL) AS null_rows,
                   COUNT(*) FILTER (WHERE {slot} IS NOT NULL AND TRIM({slot}) = '') AS empty_rows,
                   COUNT(*) FILTER (WHERE {slot} IS NOT NULL AND LOWER(TRIM({slot})) IN ({placeholder_sql})) AS placeholder_rows,
                   COUNT(*) FILTER (WHERE {slot} IS NOT NULL AND TRIM({slot}) = '0') AS zero_default_rows,
                   COUNT(*) FILTER (WHERE NOT ({expr})) AS unusable_rows
            FROM crashes WHERE crash_date IS NOT NULL AND YEAR(crash_date) BETWEEN 2013 AND 2025
            """
        ).fetchone()
        facts.append((f"{slot}_missing_null_rows_before_vehicle_filter", int(measures[1])))
        facts.append((f"{slot}_missing_empty_rows_before_vehicle_filter", int(measures[2])))
        facts.append((f"{slot}_missing_placeholder_rows_before_vehicle_filter", int(measures[3])))
        facts.append((f"{slot}_piled_at_zero_default_rows_before_vehicle_filter", int(measures[4])))
        facts.append((f"{slot}_unusable_any_form_rows_before_vehicle_filter", int(measures[5])))
        annual_missing = conn.execute(
            f"""
            SELECT YEAR(crash_date), COUNT(*) FILTER (WHERE NOT ({expr}))
            FROM crashes
            WHERE crash_date IS NOT NULL AND YEAR(crash_date) BETWEEN 2013 AND 2025
            GROUP BY YEAR(crash_date) ORDER BY YEAR(crash_date)
            """
        ).fetchall()
        for year, count in annual_missing:
            facts.append((f"{slot}_unusable_any_form_rows_before_vehicle_filter_year_{year}", int(count)))
    with (OUT / f"check_{option_id}.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
    checks[option_id] = facts

print(json.dumps({"years": yearly, "missing_dates": missing_dates, "checks_written": [1, 2]}, default=str))
