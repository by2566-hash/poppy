from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
FIRST_YEAR, LAST_YEAR = 2013, 2025
MISSING_TEXT = {"", "unspecified", "unknown", "not known", "n/a", "na", "none", "null", "nan", "not applicable", "0"}
con = duckdb.connect()
data_sql_path = str(DATA).replace("'", "''")
con.execute("CREATE VIEW crashes AS SELECT crash_date, " + ", ".join(FACTORS) + f" FROM read_parquet('{data_sql_path}')")
facts = []


def add(fact, value):
    facts.append({"fact": fact, "value": str(value)})


def missing_expr(col):
    values = ",".join("'" + x.replace("'", "''") + "'" for x in sorted(MISSING_TEXT))
    return f'("{col}" IS NULL OR lower(trim("{col}")) IN ({values}) OR regexp_full_match(trim("{col}"), \'[0-9]+\'))'


total = con.execute("SELECT COUNT(*) FROM crashes").fetchone()[0]
null_dates = con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
date_bounds = con.execute("SELECT MIN(crash_date), MAX(crash_date) FROM crashes").fetchone()
add("rows_in_file (date and five factor columns only)", total)
add("crash_date null rows in file", null_dates)
add("crash_date minimum and maximum", f"{date_bounds[0]} through {date_bounds[1]}")

year_rows = con.execute(
    "SELECT year(crash_date) AS yr, COUNT(*) AS n, MIN(crash_date) AS first_date, MAX(crash_date) AS last_date "
    "FROM crashes WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' "
    "GROUP BY yr ORDER BY yr"
).fetchall()
year_map = {int(y): (int(n), str(start), str(end)) for y, n, start, end in year_rows}
for year in range(FIRST_YEAR, LAST_YEAR + 1):
    n, first, last = year_map.get(year, (0, "None", "None"))
    add(f"rows in {year}", n)
    add(f"date extent in {year}", f"{first} through {last}")
    if n:
        add(f"{year} coverage status", "partial year" if first != f"{year}-01-01" or last != f"{year}-12-31" else "full calendar year")
    else:
        add(f"{year} coverage status", "no rows")
add("rows with non-null dates in plan years", sum(v[0] for v in year_map.values()))

period = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
period_n = sum(v[0] for v in year_map.values())
for col in FACTORS:
    missing_n = con.execute(f"SELECT COUNT(*) FROM crashes WHERE {period} AND {missing_expr(col)}").fetchone()[0]
    add(f"{col}: missing/unknown/default/impossible rows in plan years before factor filter", f"{missing_n} / {period_n}")
    add(f"{col}: missing/unknown/default/impossible share in plan years before factor filter", f"{missing_n / period_n:.8%}" if period_n else "not applicable")
    for year in range(FIRST_YEAR, LAST_YEAR + 1):
        n = year_map.get(year, (0,))[0]
        m = con.execute(f"SELECT COUNT(*) FROM crashes WHERE year(crash_date) = {year} AND {missing_expr(col)}").fetchone()[0]
        add(f"{col}: {year} missing/unknown/default/impossible rows before factor filter", f"{m} / {n}")
        add(f"{col}: {year} missing/unknown/default/impossible share before factor filter", f"{m / n:.8%}" if n else "not applicable")
        impossible = con.execute(
            f"SELECT COUNT(*) FROM crashes WHERE year(crash_date) = {year} AND regexp_full_match(trim(\"{col}\"), '[0-9]+')"
        ).fetchone()[0]
        add(f"{col}: {year} impossible numeric-code rows before factor filter", impossible)
        selected = con.execute(
            f"SELECT COUNT(*) FROM crashes WHERE year(crash_date) = {year} AND lower(trim(\"{col}\")) = 'pavement slippery'"
        ).fetchone()[0]
        add(f"{col}: {year} rows with selected value 'Pavement Slippery'", selected)
    values = con.execute(
        f"SELECT \"{col}\", COUNT(*) FROM crashes WHERE {period} GROUP BY \"{col}\" ORDER BY COUNT(*) DESC, \"{col}\" NULLS FIRST"
    ).fetchall()
    add(f"{col}: value frequencies in plan years (including null)", values)

any_selected = " OR ".join(f"lower(trim(\"{c}\")) = 'pavement slippery'" for c in FACTORS)
selected_rows = con.execute(f"SELECT COUNT(*) FROM crashes WHERE {period} AND ({any_selected})").fetchone()[0]
add("rows matching selected value in any factor field (deduplicated crash rows)", selected_rows)
for year in range(FIRST_YEAR, LAST_YEAR + 1):
    n = year_map.get(year, (0,))[0]
    selected = con.execute(f"SELECT COUNT(*) FROM crashes WHERE year(crash_date) = {year} AND ({any_selected})").fetchone()[0]
    add(f"{year}: rows matching selected value in any factor field (deduplicated crash rows)", selected)
    add(f"{year}: selected-value rows / all crash rows", f"{selected} / {n}")

import pandas as pd

pd.DataFrame(facts, columns=["fact", "value"]).to_csv(OUT / "check_1.csv", index=False)
pd.DataFrame(facts, columns=["fact", "value"]).to_csv(OUT / "check_2.csv", index=False)
print(f"Wrote data checks; {total:,} rows in file, {period_n:,} dated plan-year rows, {selected_rows:,} matching factor rows")
