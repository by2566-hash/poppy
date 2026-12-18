import csv
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]

con = duckdb.connect()
columns = ", ".join(["crash_date", *FACTORS])
con.execute(f"CREATE VIEW crashes AS SELECT {columns} FROM read_parquet('{PARQUET}')")
statements = []
for factor in FACTORS:
    statements.extend([
        f"count(*) FILTER (WHERE {factor} IS NULL)::BIGINT AS {factor}_null",
        f"count(*) FILTER (WHERE {factor} IS NOT NULL AND trim({factor}) = '')::BIGINT AS {factor}_blank",
        f"count(*) FILTER (WHERE lower(trim(coalesce({factor}, ''))) IN ('unknown', 'not known', 'not reported', 'n/a', 'na', 'none', 'null', 'no contributing factor'))::BIGINT AS {factor}_unknown",
        f"count(*) FILTER (WHERE lower(trim(coalesce({factor}, ''))) = 'unspecified')::BIGINT AS {factor}_unspecified",
        f"count(*) FILTER (WHERE regexp_matches(trim(coalesce({factor}, '')), '^[0-9]+$'))::BIGINT AS {factor}_numeric_only",
    ])
annual = con.execute(
    "SELECT year(crash_date)::INTEGER AS year, count(*)::BIGINT AS rows, min(crash_date), max(crash_date), "
    + ", ".join(statements)
    + " FROM crashes WHERE year(crash_date) BETWEEN 2012 AND 2025 GROUP BY 1 ORDER BY 1"
).fetchall()
overall = con.execute(
    "SELECT count(*)::BIGINT, " + ", ".join(statements)
    + " FROM crashes WHERE year(crash_date) BETWEEN 2012 AND 2025"
).fetchone()
annual_map = {row[0]: row for row in annual}

facts = [("population_rows_2012_2025", sum(row[1] for row in annual))]
for year in range(2012, 2026):
    row = annual_map.get(year)
    facts.append((f"population_rows_{year}", row[1] if row else 0))
    facts.append((f"date_coverage_{year}", f"{row[2]} through {row[3]}" if row else "no rows"))
    for i, factor in enumerate(FACTORS):
        base = 4 + i * 5
        facts.extend([
            (f"{factor}_null_rows_{year}", row[base] if row else 0),
            (f"{factor}_blank_rows_{year}", row[base + 1] if row else 0),
            (f"{factor}_unknown_marker_rows_{year}", row[base + 2] if row else 0),
            (f"{factor}_unspecified_rows_{year}", row[base + 3] if row else 0),
            (f"{factor}_numeric_only_impossible_rows_{year}", row[base + 4] if row else 0),
        ])
final_rows = [annual_map[year] for year in range(2013, 2026)]
facts.append(("population_rows_2013_2025", sum(row[1] for row in final_rows)))
for i, factor in enumerate(FACTORS):
    base = 4 + i * 5
    for j, quality in enumerate(["null", "blank", "unknown_marker", "unspecified", "numeric_only_impossible"]):
        facts.append((f"{factor}_{quality}_rows_2013_2025", sum(row[base + j] for row in final_rows)))

with (OUT / "check_3.csv").open("w", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)

print("Vehicle-factor quality and year coverage check completed for plan years 2012-2025.")
