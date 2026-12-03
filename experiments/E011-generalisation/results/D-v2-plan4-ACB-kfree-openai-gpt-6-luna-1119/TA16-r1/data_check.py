import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
con = duckdb.connect()
table = f"read_parquet('{DATA.as_posix()}')"
fact_cols = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
facts = []


def add(fact, value):
    facts.append({"fact": fact, "value": value})


date_summary = con.execute(
    f"SELECT count(*) AS rows, count(crash_date) AS dated_rows, "
    f"min(crash_date) AS first_date, max(crash_date) AS last_date FROM {table}"
).fetchone()
add("rows_with_missing_crash_date (excluded from population)", date_summary[0] - date_summary[1])
add("first_valid_crash_date", date_summary[2])
add("last_valid_crash_date", date_summary[3])
add("suspicious_factor_values_checked", "'1', '80' (non-label codes) and 'Illnes' (possible misspelling)")

year_rows = con.execute(
    f"SELECT year(crash_date) AS year, count(*) AS rows, min(crash_date), max(crash_date) "
    f"FROM {table} WHERE crash_date >= DATE '2013-01-01' "
    f"AND crash_date < DATE '2026-01-01' GROUP BY 1 ORDER BY 1"
).fetchall()
for year, rows, year_min, year_max in year_rows:
    add(f"population_rows_year_{year}", rows)
    coverage = "calendar-boundary dates both observed" if year_min.strftime("%m-%d") == "01-01" and year_max.strftime("%m-%d") == "12-31" else f"potentially partial: observed {year_min} through {year_max}"
    add(f"calendar_year_{year}_coverage", coverage)
add("population_rows_complete_years_2013_2025", sum(row[1] for row in year_rows))

first_date, last_date = date_summary[2], date_summary[3]
add("partial_year_2012_coverage", f"partial: begins {first_date}" if first_date.year == 2012 and first_date.strftime("%m-%d") != "01-01" else "not partial")
add("partial_year_2026_coverage", f"partial: ends {last_date}" if last_date.year == 2026 and last_date.strftime("%m-%d") != "12-31" else "not partial")

for col in fact_cols:
    col_sql = f'"{col}"'
    summary = con.execute(
        f"SELECT count(*) FILTER (WHERE {col_sql} IS NULL OR trim({col_sql}) = '' "
        f"OR lower(trim({col_sql})) IN ('unknown','not known','not reported','n/a','na','none','null')) AS missing, "
        f"count(*) FILTER (WHERE lower(trim(coalesce({col_sql}, ''))) = 'unspecified') AS unspecified "
        f"FROM {table} WHERE crash_date >= DATE '2013-01-01' "
        f"AND crash_date < DATE '2026-01-01'"
    ).fetchone()
    add(f"{col}_missing_or_unknown_rows (before alcohol-label filter)", summary[0])
    add(f"{col}_default_unspecified_rows (before alcohol-label filter)", summary[1])
    suspicious = con.execute(
        f"SELECT count(*) FILTER (WHERE {col_sql} IN ('1','80')) AS coded_values, "
        f"count(*) FILTER (WHERE {col_sql} = 'Illnes') AS misspelling FROM {table} "
        f"WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
    ).fetchone()
    add(f"{col}_suspicious_code_or_misspelling_rows (before alcohol-label filter)", sum(suspicious))

for option_id in (1, 2):
    path = OUT / f"check_{option_id}.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(facts)

    plan_path = OUT / f"plan_{option_id}.json"
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    plan["data_check"] = {
        "check_file": f"check_{option_id}.csv",
        "interpretation": "The file begins on 2012-07-01 and ends on 2026-06-11, so the edge calendar years 2012 and 2026 are partial. The contributing-factor fields contain missing/unknown entries, the default 'Unspecified' label, and a small number of suspicious code/misspelling values. Alcohol labels are therefore recorded contributing factors, not a complete census of alcohol involvement. The check counts these conditions by factor column on the complete-year population before applying the alcohol-label filter.",
        "decision": "Exclude the partial edge years 2012 and 2026 from the final year-to-year comparison; retain all valid-date rows in complete calendar years 2013-2025. Keep the full-year population and report the field-specific missing/unknown, Unspecified, and suspicious-code/misspelling counts; exact alcohol-label rows define the measured numerator, while other, placeholder, and suspicious values remain in the population but do not qualify.",
        "change_from_initial_plan": "Limit years from every represented year to complete calendar years 2013-2025 because the data check shows the first and last represented years are partial."
    }
    plan["status"] = "final"
    plan["population"] = "All police-reported NYC motor vehicle crash rows with a valid crash_date in complete calendar years 2013-2025."
    plan["years"] = "Complete calendar years 2013-2025; partial edge years 2012 and 2026 are excluded."
    plan["filters"] = [
        "Valid crash_date in complete calendar years 2013-2025.",
        "A crash qualifies for the alcohol-related numerator if any of the five contributing-factor columns exactly equals 'Alcohol Involvement'."
    ]
    if option_id == 1:
        plan["limitations"] = "Only complete calendar years are compared: 2012 (2012-07-01 onward) and 2026 (through 2026-06-11) are partial and excluded. Contributing factors are police-recorded labels; missing, unknown, Unspecified, or suspicious factor entries mean some alcohol involvement may not be identifiable, and a recorded factor does not establish causation."
    else:
        plan["limitations"] = "Only complete calendar years are compared: 2012 (2012-07-01 onward) and 2026 (through 2026-06-11) are partial and excluded. Contributing factors are police-recorded labels; missing, unknown, Unspecified, or suspicious factor entries can leave some alcohol involvement unobservable, and a recorded factor does not establish causation. The annual denominator is all valid-date crash rows, including rows without an informative factor label."
    plan_path.write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
