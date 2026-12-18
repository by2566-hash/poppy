import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
MISSING_MARKERS = ["", "UNKNOWN", "UNSPECIFIED", "N/A", "NA", "NOT APPLICABLE", "NONE"]

con = duckdb.connect()
source = "read_parquet(?)"
facts = []


def add(fact, value):
    facts.append({"fact": str(fact), "value": str(value)})


all_dates = con.execute(
    f"SELECT min(crash_date), max(crash_date), count(*) FILTER (WHERE crash_date IS NULL) "
    f"FROM {source}", [str(PARQUET)]
).fetchone()
add("crash_date missing rows in file (no year can be assigned)", all_dates[2])
add("crash_date first date in file", all_dates[0])
add("crash_date last date in file", all_dates[1])

base = con.execute(
    f"SELECT year(crash_date) AS yr, count(*) AS rows, min(crash_date) AS first_date, "
    f"max(crash_date) AS last_date FROM {source} "
    "WHERE crash_date >= DATE '2013-01-01' GROUP BY yr ORDER BY yr",
    [str(PARQUET)],
).df()

for row in base.itertuples(index=False):
    add(f"year {row.yr}: population crash rows", row.rows)
    add(f"year {row.yr}: first crash_date", row.first_date)
    add(f"year {row.yr}: last crash_date", row.last_date)

latest_year = int(base["yr"].max()) if len(base) else None
for row in base.itertuples(index=False):
    partial = int(row.yr) == latest_year and str(row.last_date)[:10] < f"{int(row.yr)}-12-31"
    add(f"year {row.yr}: partial-year coverage inferred from date bounds", "yes" if partial else "no")

factor_sql = ", ".join(f'"{c}"' for c in FACTORS)
annual = con.execute(
    f"SELECT year(crash_date) AS yr, {factor_sql} FROM {source} "
    "WHERE crash_date >= DATE '2013-01-01'",
    [str(PARQUET)],
).df()

for col in FACTORS:
    normalized = annual[col].fillna("").astype(str).str.strip().str.upper()
    is_missing = normalized.isin(MISSING_MARKERS)
    for yr in sorted(annual["yr"].dropna().unique().astype(int)):
        mask = annual["yr"].eq(yr)
        n = int(mask.sum())
        miss = int((mask & is_missing).sum())
        speeds = int((mask & normalized.eq("UNSAFE SPEED")).sum())
        defaults = int((mask & normalized.isin(["UNSPECIFIED", "UNKNOWN", "NONE"])).sum())
        numeric_codes = int((mask & normalized.str.fullmatch(r"\d+(\.\d+)?", na=False)).sum())
        add(f"{col}, year {yr}: missing rows (NULL/blank/unknown marker)", miss)
        add(f"{col}, year {yr}: missing share", f"{miss / n:.8f}" if n else "NA")
        add(f"{col}, year {yr}: default marker rows (Unspecified/Unknown/None)", defaults)
        add(f"{col}, year {yr}: non-category numeric-code rows", numeric_codes)
        add(f'{col}, year {yr}: rows with selected value "Unsafe Speed"', speeds)

# Preserve the observed factor labels to identify impossible or non-standard values
# without inspecting any columns outside the plans.
for col in FACTORS:
    labels = con.execute(
        f'SELECT DISTINCT "{col}" FROM {source} '
        "WHERE crash_date >= DATE '2013-01-01' ORDER BY 1 NULLS FIRST",
        [str(PARQUET)],
    ).fetchall()
    observed = ["<NULL>" if v[0] is None else str(v[0]) for v in labels]
    add(f"{col}: distinct recorded labels (for missing/impossible-value review)", json.dumps(observed, ensure_ascii=False))

out_df = pd.DataFrame(facts, columns=["fact", "value"])
for plan_id in (1, 2):
    out_df.to_csv(OUT / f"check_{plan_id}.csv", index=False)
