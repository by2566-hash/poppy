import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
YEARS = range(2013, 2026)
VALID_BOROUGHS = {
    "BRONX",
    "BROOKLYN",
    "MANHATTAN",
    "QUEENS",
    "STATEN ISLAND",
}
UNKNOWN_TOKENS = {
    "",
    "UNKNOWN",
    "UNSPECIFIED",
    "NOT REPORTED",
    "N/A",
    "NA",
    "NONE",
    "NULL",
}

con = duckdb.connect()
parquet_sql_path = str(PARQUET).replace("'", "''")
con.execute(
    f"CREATE VIEW crashes AS SELECT crash_date, borough FROM read_parquet('{parquet_sql_path}')"
)

year_rows = con.execute(
    """
    SELECT year(crash_date)::INTEGER AS yr,
           count(*)::BIGINT AS n,
           min(crash_date) AS first_date,
           max(crash_date) AS last_date
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY yr
    ORDER BY yr
    """
).fetchall()
per_year = {row[0]: row for row in year_rows}
facts = []
total = sum(row[1] for row in year_rows)
facts.append(("plan_population_rows_2013_2025", total))
for year in YEARS:
    row = per_year.get(year)
    count = row[1] if row else 0
    first_date = row[2].isoformat() if row and row[2] else None
    last_date = row[3].isoformat() if row and row[3] else None
    facts.append((f"rows_in_{year}", count))
    expected_start = f"{year}-01-01"
    expected_end = f"{year}-12-31"
    partial = not row or first_date != expected_start or last_date != expected_end
    facts.append(
        (
            f"coverage_{year}",
            json.dumps(
                {
                    "first_date": first_date,
                    "last_date": last_date,
                    "covers_only_part_of_year": partial,
                },
                separators=(",", ":"),
            ),
        )
    )

borough_values = con.execute(
    """
    SELECT borough, count(*)::BIGINT AS n
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY borough
    ORDER BY n DESC, borough
    """
).fetchall()
missing_count = 0
invalid_count = 0
invalid_value_counts = []
for value, count in borough_values:
    normalized = value.strip().upper() if value is not None else None
    if normalized is None or normalized in UNKNOWN_TOKENS:
        missing_count += count
    if normalized not in VALID_BOROUGHS:
        invalid_count += count
        label = "<NULL>" if value is None else value
        invalid_value_counts.append({"value": label, "rows": count})
facts.append(("borough_missing_or_unknown_rows", missing_count))
facts.append(("borough_invalid_or_nonborough_rows", invalid_count))
facts.append(
    (
        "borough_invalid_or_nonborough_value_counts",
        json.dumps(invalid_value_counts, ensure_ascii=False, separators=(",", ":")),
    )
)
facts.append(("borough_rows_retained_in_unknown_invalid_group", invalid_count))

for framing_id in (1, 2):
    with (OUT / f"check_{framing_id}.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
