import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = ("unknown", "unk", "unspecified", "n/a", "na", "none", "not reported", "not known", "not applicable", "missing")
YEAR_FILTER = "year(crash_date) BETWEEN 2013 AND 2025"
conn = duckdb.connect()
conn.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{str(DATA).replace(chr(39), chr(39) * 2)}')")


def scalar(sql, params=None):
    return conn.execute(sql, params or []).fetchone()[0]


for option_id in (1, 2, 3):
    facts = []

    def add(fact, value):
        facts.append((fact, value))

    add("Rows with missing crash_date in final-plan years", scalar(f"SELECT count(*) FROM crashes WHERE {YEAR_FILTER} AND crash_date IS NULL"))
    add("Rows in final-plan years", scalar(f"SELECT count(*) FROM crashes WHERE {YEAR_FILTER}"))
    add("Rows with missing crash_date in the file", scalar("SELECT count(*) FROM crashes WHERE crash_date IS NULL"))
    add("Rows at common default crash_date 1900-01-01 in final-plan years", scalar(f"SELECT count(*) FROM crashes WHERE {YEAR_FILTER} AND crash_date = DATE '1900-01-01'"))
    add("Rows at common default crash_date 1970-01-01 in final-plan years", scalar(f"SELECT count(*) FROM crashes WHERE {YEAR_FILTER} AND crash_date = DATE '1970-01-01'"))

    annual = conn.execute(
        "SELECT year(crash_date) AS year, count(*) AS dated_rows, min(crash_date), max(crash_date), "
        "count(*) FILTER (WHERE " + " OR ".join(
            f"(NULLIF(trim(coalesce({c}, '')), '') IS NOT NULL AND lower(trim({c})) NOT IN {UNKNOWN} AND NOT regexp_matches(trim({c}), '^[0-9]+$|[[:cntrl:]]'))"
            for c in FACTORS
        ) + ") AS rows_with_factor_info "
        f"FROM crashes WHERE {YEAR_FILTER} GROUP BY 1 ORDER BY 1"
    ).fetchall()
    for year, dated_rows, year_min, year_max, rows_with_factor_info in annual:
        add(f"Rows in plan years, {year}", dated_rows)
        add(f"Earliest crash_date observed in {year}", year_min.isoformat())
        add(f"Latest crash_date observed in {year}", year_max.isoformat())
        if option_id == 3:
            add(f"Plan population rows with at least one usable factor, {year}", rows_with_factor_info)

    edge_year_rows = conn.execute(
        "SELECT year(crash_date), count(*) FROM crashes WHERE year(crash_date) IN (2012, 2026) GROUP BY 1 ORDER BY 1"
    ).fetchall()
    for year, count in edge_year_rows:
        add(f"Rows excluded because partial year {year}", count)

    min_date, max_date = conn.execute("SELECT min(crash_date), max(crash_date) FROM crashes WHERE crash_date IS NOT NULL").fetchone()
    if min_date:
        add("Earliest crash_date in plan years", min_date.isoformat())
        add("Latest crash_date in plan years", max_date.isoformat())
        add("First year is partial by observed date bounds", min_date.month != 1 or min_date.day != 1)
        add("Last year is partial by observed date bounds", max_date.month != 12 or max_date.day != 31)

    for col in FACTORS:
        rows = conn.execute(
            f"SELECT count(*) AS total, "
            f"count(*) FILTER (WHERE {col} IS NULL OR trim({col}) = '') AS null_or_empty, "
            f"count(*) FILTER (WHERE lower(trim(coalesce({col}, ''))) IN {UNKNOWN}) AS unknown_or_default, "
            f"count(*) FILTER (WHERE trim(coalesce({col}, '')) <> '' "
            f"AND regexp_matches(trim({col}), '^[0-9]+$|[[:cntrl:]]')) AS malformed "
        f"FROM crashes WHERE {YEAR_FILTER}"
        ).fetchone()
        add(f"{col}: dated rows checked before factor filter", rows[0])
        add(f"{col}: NULL or empty values", rows[1])
        add(f"{col}: unknown/default sentinel values", rows[2])
        add(f"{col}: malformed numeric/control-character values", rows[3])

    no_factor = conn.execute(
        "SELECT year(crash_date), count(*) FROM crashes WHERE " + YEAR_FILTER + " AND NOT (" + " OR ".join(
            f"(NULLIF(trim(coalesce({c}, '')), '') IS NOT NULL AND lower(trim({c})) NOT IN {UNKNOWN} AND NOT regexp_matches(trim({c}), '^[0-9]+$|[[:cntrl:]]'))"
            for c in FACTORS
        ) + ") GROUP BY 1 ORDER BY 1"
    ).fetchall()
    if option_id == 3:
        for year, count in no_factor:
            add(f"Plan-year rows excluded for no usable contributing-factor value, {year}", count)
    else:
        for year, count in no_factor:
            add(f"Plan-year rows with no usable contributing-factor value, {year}", count)

    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

    print(f"check_{option_id}: {len(facts)} facts; years={len(annual)}; dates={min_date}..{max_date}")
