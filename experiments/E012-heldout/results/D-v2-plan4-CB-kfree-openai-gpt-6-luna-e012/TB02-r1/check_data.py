import csv
import duckdb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
YEARS = list(range(2012, 2026))

con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, contributing_factor_vehicle_1 FROM read_parquet('{PARQUET}')")
annual = con.execute(
    """SELECT year(crash_date)::INTEGER AS year, count(*)::BIGINT AS rows,
              min(crash_date) AS first_date, max(crash_date) AS last_date,
              count(*) FILTER (WHERE contributing_factor_vehicle_1 IS NULL)::BIGINT AS factor_null,
              count(*) FILTER (WHERE contributing_factor_vehicle_1 IS NOT NULL AND trim(contributing_factor_vehicle_1) = '')::BIGINT AS factor_blank,
              count(*) FILTER (WHERE lower(trim(coalesce(contributing_factor_vehicle_1, ''))) IN
                  ('unknown', 'not known', 'not reported', 'n/a', 'na', 'none', 'null', 'no contributing factor'))::BIGINT AS factor_unknown,
              count(*) FILTER (WHERE lower(trim(coalesce(contributing_factor_vehicle_1, ''))) = 'unspecified')::BIGINT AS factor_unspecified,
              count(*) FILTER (WHERE contributing_factor_vehicle_1 IS NOT NULL AND trim(contributing_factor_vehicle_1) <> '' AND
                  lower(trim(contributing_factor_vehicle_1)) NOT IN ('unknown', 'unspecified', 'not known', 'not reported', 'n/a', 'na', 'none', 'null', 'no contributing factor') AND
                  NOT regexp_matches(trim(contributing_factor_vehicle_1), '^[0-9]+$'))::BIGINT AS factor_usable,
              count(*) FILTER (WHERE regexp_matches(trim(coalesce(contributing_factor_vehicle_1, '')), '^[0-9]+$'))::BIGINT AS factor_impossible_numeric
       FROM crashes
       WHERE year(crash_date) BETWEEN 2012 AND 2025
       GROUP BY 1 ORDER BY 1"""
).fetchall()
annual_by_year = {row[0]: row for row in annual}
overall = con.execute(
    """SELECT count(*)::BIGINT,
              min(crash_date), max(crash_date),
              count(*) FILTER (WHERE contributing_factor_vehicle_1 IS NULL)::BIGINT,
              count(*) FILTER (WHERE contributing_factor_vehicle_1 IS NOT NULL AND trim(contributing_factor_vehicle_1) = '')::BIGINT,
              count(*) FILTER (WHERE lower(trim(coalesce(contributing_factor_vehicle_1, ''))) IN
                  ('unknown', 'not known', 'not reported', 'n/a', 'na', 'none', 'null', 'no contributing factor'))::BIGINT,
              count(*) FILTER (WHERE lower(trim(coalesce(contributing_factor_vehicle_1, ''))) = 'unspecified')::BIGINT,
              count(*) FILTER (WHERE contributing_factor_vehicle_1 IS NOT NULL AND trim(contributing_factor_vehicle_1) <> '' AND
                  lower(trim(contributing_factor_vehicle_1)) NOT IN ('unknown', 'unspecified', 'not known', 'not reported', 'n/a', 'na', 'none', 'null', 'no contributing factor') AND
                  NOT regexp_matches(trim(contributing_factor_vehicle_1), '^[0-9]+$'))::BIGINT,
              count(*) FILTER (WHERE regexp_matches(trim(coalesce(contributing_factor_vehicle_1, '')), '^[0-9]+$'))::BIGINT
       FROM crashes WHERE year(crash_date) BETWEEN 2012 AND 2025"""
).fetchone()

facts = []
facts.append(("population_rows_2012_2025", overall[0]))
for year in YEARS:
    row = annual_by_year.get(year)
    facts.append((f"population_rows_{year}", row[1] if row else 0))
    facts.append((f"primary_factor_null_rows_{year}", row[4] if row else 0))
    facts.append((f"primary_factor_blank_rows_{year}", row[5] if row else 0))
    facts.append((f"primary_factor_unknown_marker_rows_{year}", row[6] if row else 0))
    facts.append((f"primary_factor_unspecified_rows_{year}", row[7] if row else 0))
    facts.append((f"usable_primary_factor_rows_{year}", row[8] if row else 0))
    facts.append((f"primary_factor_numeric_only_impossible_rows_{year}", row[9] if row else 0))
    if row:
        facts.append((f"date_coverage_{year}", f"{row[2]} through {row[3]}"))
    else:
        facts.append((f"date_coverage_{year}", "no rows"))
facts.extend([
    ("primary_factor_null_rows_2012_2025", overall[3]),
    ("primary_factor_blank_rows_2012_2025", overall[4]),
    ("primary_factor_unknown_marker_rows_2012_2025", overall[5]),
    ("primary_factor_unspecified_rows_2012_2025", overall[6]),
    ("usable_primary_factor_rows_2012_2025", overall[7]),
    ("primary_factor_numeric_only_impossible_rows_2012_2025", overall[8]),
])
final_rows = [annual_by_year[year] for year in range(2013, 2026)]
facts.extend([
    ("population_rows_2013_2025", sum(row[1] for row in final_rows)),
    ("primary_factor_null_rows_2013_2025", sum(row[4] for row in final_rows)),
    ("primary_factor_blank_rows_2013_2025", sum(row[5] for row in final_rows)),
    ("primary_factor_unknown_marker_rows_2013_2025", sum(row[6] for row in final_rows)),
    ("primary_factor_unspecified_rows_2013_2025", sum(row[7] for row in final_rows)),
    ("usable_primary_factor_rows_2013_2025", sum(row[8] for row in final_rows)),
    ("primary_factor_numeric_only_impossible_rows_2013_2025", sum(row[9] for row in final_rows)),
])

with (OUT / "check_1.csv").open("w", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)

facts_2 = []
for fact, value in facts:
    if fact.startswith("population_rows_"):
        year_span = fact.removeprefix("population_rows_")
        facts_2.append((f"all_crash_rows_before_primary_factor_filter_{year_span}", value))
        usable_key = f"usable_primary_factor_rows_{year_span}"
        usable = dict(facts).get(usable_key, 0)
        facts_2.append((fact, usable))
    else:
        facts_2.append((fact, value))
with (OUT / "check_2.csv").open("w", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["fact", "value"])
    writer.writerows(facts_2)

print("Rows and factor quality check completed for plan years 2012-2025.")
