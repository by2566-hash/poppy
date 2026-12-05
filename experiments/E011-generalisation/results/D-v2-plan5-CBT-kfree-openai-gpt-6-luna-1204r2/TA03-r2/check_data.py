import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = {"", "unknown", "unspecified", "not known", "not reported", "not applicable", "n/a", "na", "null", "none"}


def missing_expr(col):
    return f"({col} IS NULL OR lower(trim({col})) IN ({','.join(repr(x) for x in UNKNOWN)}) OR regexp_full_match(trim({col}), '[0-9]+'))"


con = duckdb.connect()
con.execute("SET TimeZone='UTC'")
con.execute(f"CREATE VIEW crash_rows AS SELECT crash_date, {', '.join(FACTORS)} FROM read_parquet('{PARQUET}') WHERE crash_date >= DATE '2013-01-01'")

year_rows = con.execute("""
    SELECT year(crash_date) AS y, count(*) AS n,
           min(crash_date) AS first_date, max(crash_date) AS last_date
    FROM crash_rows GROUP BY y ORDER BY y
""").fetchall()
year_counts = {int(y): int(n) for y, n, _, _ in year_rows}
fact_rows = []


def add(fact, value):
    fact_rows.append({"fact": fact, "value": value})


add("planned_year_range", "2013 onward; all file rows whose crash_date year is at least 2013")
for y, n, first, last in year_rows:
    add(f"year_{y}_crash_rows", n)
    add(f"year_{y}_date_coverage", f"{first} through {last}")
    if y > year_rows[0][0]:
        prev_n = year_counts[int(y) - 1]
        add(f"year_{int(y)-1}_to_{y}_row_count_change", int(n) - prev_n)
for i, (y, n, first, last) in enumerate(year_rows):
    if i == 0 or i == len(year_rows) - 1:
        complete = (str(first) == f"{y}-01-01" and str(last) == f"{y}-12-31")
        add(f"year_{y}_partial_year_assessment", "appears complete based on min/max dates" if complete else "partial calendar year based on min/max dates")

for col in FACTORS:
    # Missing-like values are counted before any factor-value filters are applied.
    totals = con.execute(f"""
        SELECT count(*) AS n,
               count(*) FILTER (WHERE {missing_expr(col)}) AS missing_like,
               count(*) FILTER (WHERE regexp_full_match(trim({col}), '[0-9]+')) AS impossible_numeric
        FROM crash_rows
    """).fetchone()
    add(f"{col}_rows_2013_onward", int(totals[0]))
    add(f"{col}_missing_unknown_or_impossible_rows_2013_onward", int(totals[1]))
    add(f"{col}_missing_unknown_or_impossible_share_2013_onward", float(totals[1]) / int(totals[0]) if totals[0] else None)
    add(f"{col}_impossible_numeric_rows_2013_onward", int(totals[2]))

    by_year = con.execute(f"""
        SELECT year(crash_date) AS y, count(*) AS n,
               count(*) FILTER (WHERE {missing_expr(col)}) AS m,
               count(*) FILTER (WHERE regexp_full_match(trim({col}), '[0-9]+')) AS impossible_numeric
        FROM crash_rows GROUP BY y ORDER BY y
    """).fetchall()
    for y, n, m, impossible_numeric in by_year:
        add(f"{col}_year_{y}_missing_unknown_or_impossible_share", float(m) / int(n))
        add(f"{col}_year_{y}_missing_unknown_or_impossible_rows", int(m))
        add(f"{col}_year_{y}_impossible_numeric_rows", int(impossible_numeric))

    # Full categorical counts disclose default/sentinel piles and support the selected speeding group.
    counts = con.execute(f"""
        SELECT year(crash_date) AS y, coalesce(nullif(trim({col}), ''), '<NULL_OR_BLANK>') AS v, count(*) AS n
        FROM crash_rows GROUP BY y, v ORDER BY y, n DESC, v
    """).fetchall()
    for y, value, n in counts:
        add(f"{col}_year_{y}_value_{json.dumps(value, ensure_ascii=False)}_rows", int(n))

# Row-level usable-factor coverage is a planned denominator filter for option 2.
all_usable_expr = " OR ".join([f"({c} IS NOT NULL AND lower(trim({c})) NOT IN ({','.join(repr(x) for x in UNKNOWN)}) AND NOT regexp_full_match(trim({c}), '[0-9]+'))" for c in FACTORS])
for y, n, _, _ in year_rows:
    usable = con.execute(f"""
        SELECT count(*) FILTER (WHERE {all_usable_expr})
        FROM crash_rows WHERE year(crash_date) = {int(y)}
    """).fetchone()[0]
    add(f"year_{y}_rows_with_any_usable_factor", int(usable))
    add(f"year_{y}_rows_with_no_usable_factor", int(n) - int(usable))
    add(f"year_{y}_share_with_no_usable_factor", (int(n) - int(usable)) / int(n))

for plan_id in (1, 2):
    path = OUT / f"check_{plan_id}.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(fact_rows)

print(json.dumps({"years": year_rows, "fact_count": len(fact_rows)}, default=str))
