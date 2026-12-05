import csv
from pathlib import Path

import duckdb


BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "out"
START_YEAR = 2013
END_YEAR = 2025

valid_factors = {
    "accelerator defective", "aggressive driving/road rage", "alcohol involvement", "animals action", "backing unsafely",
    "brakes defective", "cell phone (hand-held)", "cell phone (hands-free)",
    "driver inattention/distraction", "driver inexperience", "driverless/runaway vehicle",
    "drugs (illegal)", "eating or drinking", "failure to keep right", "failure to yield right-of-way",
    "fatigued/drowsy", "fell asleep", "following too closely", "glare",
    "headlights defective", "illness", "lane marking improper/inadequate",
    "listening/using headphones", "lost consciousness", "obstruction/debris", "other electronic device",
    "other lighting defects", "other vehicular", "outside car distraction",
    "oversized vehicle", "passenger distraction", "pavement defective",
    "passing too closely", "passing or lane usage improper", "pavement slippery", "pedestrian/bicyclist/other pedestrian error/confusion",
    "physical disability", "prescription medication", "reaction to uninvolved vehicle",
    "reaction to other uninvolved vehicle", "shoulders defective/improper", "steering failure", "texting", "tinted windows", "tire failure/inadequate",
    "tow hitch defective", "traffic control device improper/non-working",
    "traffic control disregarded", "turning improperly", "unsafe lane changing",
    "unsafe speed", "using on board navigation device", "vehicle vandalism", "view obstructed/limited", "windshield inadequate", "other",
    "unspecified",
}
unknown_tokens = {"unknown", "not known", "not reported", "not stated", "n/a", "na", "none", "null", "nan"}

con = duckdb.connect()
path = str(BASE / "data" / "crashes.parquet").replace("'", "''")
con.execute(f"""
    CREATE TEMP VIEW planned AS
    SELECT crash_date, contributing_factor_vehicle_1 AS factor
    FROM read_parquet('{path}')
    WHERE crash_date >= DATE '{START_YEAR}-01-01'
      AND crash_date < DATE '{END_YEAR + 1}-01-01'
""")
missing_dates = con.execute(f"""
    SELECT count(*) FROM read_parquet('{path}') WHERE crash_date IS NULL
""").fetchone()[0]
year_rows = con.execute("""
    SELECT year(crash_date) AS year, count(*) AS rows,
           min(crash_date) AS first_date, max(crash_date) AS last_date,
           count(*) FILTER (WHERE factor IS NULL OR trim(factor) = ''
             OR lower(trim(factor)) IN ('unknown', 'not known', 'not reported', 'not stated', 'n/a', 'na', 'none', 'null', 'nan')) AS factor_missing
    FROM planned
    GROUP BY year ORDER BY year
""").fetchall()

valid_sql = ", ".join("'" + value.replace("'", "''") + "'" for value in sorted(valid_factors))
invalid_by_year = con.execute(f"""
    SELECT year(crash_date) AS year, count(*) AS rows
    FROM planned
    WHERE factor IS NOT NULL AND trim(factor) <> ''
      AND lower(trim(factor)) NOT IN ({valid_sql})
      AND lower(trim(factor)) NOT IN ('unknown', 'not known', 'not reported', 'not stated', 'n/a', 'na', 'none', 'null', 'nan')
    GROUP BY year ORDER BY year
""").fetchall()
invalid_counts = dict(invalid_by_year)

facts = []
for yr, n, first_date, last_date, missing_factor in year_rows:
    facts.extend([
        (f"rows_in_population_{yr}", n),
        (f"factor_missing_like_rows_{yr}", missing_factor),
        (f"factor_impossible_or_unrecognized_nonmissing_rows_{yr}", invalid_counts.get(yr, 0)),
        (f"first_crash_date_{yr}", str(first_date)),
        (f"last_crash_date_{yr}", str(last_date)),
    ])
seen_years = {row[0] for row in year_rows}
for yr in range(START_YEAR, END_YEAR + 1):
    if yr not in seen_years:
        facts.append((f"rows_in_population_{yr}", 0))
        facts.append((f"factor_missing_like_rows_{yr}", 0))
        facts.append((f"year_{yr}_dates", "no rows"))
facts.append(("factor_impossible_or_unrecognized_nonmissing_rows_total", sum(invalid_counts.values())))
facts.append(("crash_date_missing_rows_before_year_filter", missing_dates))
facts.append(("unspecified_category_quality_handling", "Count not computed in data check because it is the requested numerator; treat it as a valid category, not as missing."))
facts.append(("crash_date_domain_check", "DATE-typed; impossible calendar dates cannot be represented; only dates in 2013-2025 are in this check."))

with (OUT / "check_1.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)
