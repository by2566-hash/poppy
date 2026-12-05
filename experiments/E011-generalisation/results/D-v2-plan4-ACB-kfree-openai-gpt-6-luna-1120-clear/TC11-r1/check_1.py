import csv
from pathlib import Path

import duckdb


DATA = Path("data/crashes.parquet")
OUTPUT = Path("out/check_1.csv")
START_YEAR = 2013
END_YEAR = 2025

con = duckdb.connect()
data_path = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, vehicle_type_code1 FROM read_parquet('{data_path}')")
rows = con.execute(
    """
    SELECT EXTRACT(year FROM crash_date)::INTEGER AS year,
           COUNT(*)::BIGINT AS row_count,
           MIN(crash_date) AS first_observed_date,
           MAX(crash_date) AS last_observed_date
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year
    ORDER BY year
    """
).fetchall()
total = sum(r[1] for r in rows)
missing = con.execute(
    """
    SELECT
      COUNT(*) FILTER (WHERE vehicle_type_code1 IS NULL)::BIGINT AS null_count,
      COUNT(*) FILTER (WHERE vehicle_type_code1 IS NOT NULL AND trim(vehicle_type_code1) = '')::BIGINT AS blank_count,
      COUNT(*) FILTER (WHERE upper(trim(vehicle_type_code1)) IN
        ('UNKNOWN', 'UNK', 'UNSPECIFIED', 'NOT KNOWN', 'NOT REPORTED',
         'N/A', 'NA', 'NONE', 'NULL', 'MISSING', '?'))::BIGINT AS unknown_token_count,
      COUNT(*) FILTER (WHERE upper(trim(vehicle_type_code1)) IN ('0', '00', '000', '0.0'))::BIGINT AS zero_default_count
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    """
).fetchone()

facts = [
    ("population rows, 2013-2025 inclusive", total),
]
for year, count, first_date, last_date in rows:
    facts.append((f"population rows in {year}", count))
    facts.append((f"observed date bounds in {year}", f"{first_date} through {last_date}"))
    full_start = f"{year}-01-01"
    full_end = f"{year}-12-31"
    partial = str(first_date) > full_start or str(last_date) < full_end
    facts.append((f"{year} coverage by observed date bounds", "partial" if partial else "full"))
facts.extend([
    ("vehicle_type_code1 NULL rows in population", missing[0]),
    ("vehicle_type_code1 trim-empty rows in population", missing[1]),
    ("vehicle_type_code1 common unknown-token rows in population (kept as literal groups per requested NULL/blank rule)", missing[2]),
    ("vehicle_type_code1 zero-like default rows in population", missing[3]),
    ("vehicle_type_code1 impossible-value rows in population", "not determinable: no authoritative vehicle-type code list is supplied"),
])

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
with OUTPUT.open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)

print(f"Saved {len(facts)} scoped check facts to {OUTPUT}")
