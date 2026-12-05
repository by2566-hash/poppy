import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
START_YEAR, END_YEAR = 2013, 2025

con = duckdb.connect()
source = (ROOT / "data" / "crashes.parquet").as_posix().replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{source}')")

year_rows = con.execute(
    """SELECT year(crash_date)::INTEGER AS yr, count(*) AS rows,
              min(crash_date) AS first_date, max(crash_date) AS last_date
       FROM crashes
       WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
       GROUP BY yr ORDER BY yr"""
).fetchall()

exprs = ["count(*) AS rows"]
for i, col in enumerate(FACTORS):
    quoted = f'"{col}"'
    normalized = f"lower(trim(coalesce({quoted}, '')))"
    exprs.extend([
        f"count(*) FILTER (WHERE {quoted} IS NULL OR {normalized} IN ('', 'unknown', 'unspecified', 'not specified', 'not reported', 'n/a', 'na', 'none', 'null', 'not applicable')) AS f{i}_missing_unknown",
        f"count(*) FILTER (WHERE {normalized} = 'unsafe speed') AS f{i}_unsafe_speed",
        f"count(*) FILTER (WHERE {normalized} = 'unspecified') AS f{i}_unspecified",
        f"count(*) FILTER (WHERE {normalized} = 'other') AS f{i}_other",
    ])
aggregate = con.execute(
    "SELECT year(crash_date)::INTEGER AS yr, " + ", ".join(exprs)
    + " FROM crashes WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' GROUP BY yr ORDER BY yr"
).fetchdf()
overall = con.execute(
    "SELECT " + ", ".join(exprs)
    + " FROM crashes WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
).fetchone()

facts = []
def fact(name, value):
    facts.append({"fact": name, "value": str(value)})

total = int(overall[0])
fact("planned population rows, 2013-2025", total)
for yr, n, first, last in year_rows:
    fact(f"crash rows in {yr}", n)
    fact(f"date coverage in {yr}", f"{first} through {last}; {'partial calendar year' if str(first)[:4] != str(yr) or str(first)[5:] != '01-01' or str(last)[5:] != '12-31' else 'full calendar year'}")

offsets = {"rows": 0}
for i, col in enumerate(FACTORS):
    base = 1 + i * 4
    missing_n = int(overall[base])
    unspecified_n = int(overall[base + 2])
    other_n = int(overall[base + 3])
    fact(f"{col}: missing/unknown/unspecified-like values in 2013-2025 (pre-classification)", f"{missing_n} rows ({missing_n / total:.6%})")
    fact(f"{col}: 'Unspecified' default-like value in 2013-2025", f"{unspecified_n} rows ({unspecified_n / total:.6%})")
    fact(f"{col}: 'Other' category in 2013-2025", f"{other_n} rows ({other_n / total:.6%})")
    labels = con.execute(
        f"SELECT coalesce(\"{col}\", '<NULL>') AS label, count(*) AS n "
        f"FROM crashes WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' "
        f"GROUP BY label ORDER BY n DESC"
    ).fetchall()
    fact(f"{col}: distinct recorded labels and row counts in 2013-2025", "; ".join(f"{label}={n}" for label, n in labels))
    label_counts = dict(labels)
    for anomalous in ("80", "1", "Illnes"):
        if anomalous in label_counts:
            fact(f"{col}: unexpected/impossible-looking label {anomalous!r} in 2013-2025", label_counts[anomalous])
    for _, row in aggregate.iterrows():
        yr = int(row["yr"])
        n = int(row["rows"])
        miss = int(row[f"f{i}_missing_unknown"])
        speed = int(row[f"f{i}_unsafe_speed"])
        unspecified = int(row[f"f{i}_unspecified"])
        other = int(row[f"f{i}_other"])
        fact(f"{col}: missing/unknown/unspecified-like share in {yr}", f"{miss}/{n} ({miss / n:.6%})")
        fact(f"{col}: exact 'Unsafe Speed' values in {yr}", speed)
        fact(f"{col}: 'Unspecified' values in {yr}", unspecified)
        fact(f"{col}: 'Other' values in {yr}", other)

for plan_id in (1, 2):
    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(facts)

con.close()
