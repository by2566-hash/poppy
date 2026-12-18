import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent
OUT.mkdir(exist_ok=True)

# Only columns required by the initial plans are read.
con = duckdb.connect()
data_path = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, cross_street_name, number_of_persons_injured, number_of_persons_killed FROM read_parquet('{data_path}')")

years = con.execute("""
    SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
           COUNT(*) AS rows,
           MIN(crash_date) AS first_date,
           MAX(crash_date) AS last_date
    FROM crashes
    WHERE crash_date IS NOT NULL
    GROUP BY 1 ORDER BY 1
""").fetchall()
if not years:
    raise RuntimeError("No rows with crash_date")

complete_years = []
partial = []
for year, count, first_date, last_date in years:
    full_first = first_date.isoformat() == f"{year:04d}-01-01"
    full_last = last_date.isoformat() == f"{year:04d}-12-31"
    if full_first and full_last:
        complete_years.append(year)
    else:
        partial.append((year, first_date, last_date, count))
if not complete_years:
    raise RuntimeError("No complete calendar years based on observed date endpoints")

year_sql = ",".join(str(y) for y in complete_years)
missing_tokens = ("UNKNOWN", "UNKN", "N/A", "NA", "NONE", "NULL", "NOT PROVIDED", "NOT KNOWN", "UNSPECIFIED", "?")
token_sql = ",".join("'" + token.replace("'", "''") + "'" for token in missing_tokens)

def category_expr(column):
    val = f"UPPER(TRIM(CAST({column} AS VARCHAR)))"
    return f"""CASE
        WHEN {column} IS NULL OR TRIM(CAST({column} AS VARCHAR)) = '' THEN 'No cross street recorded (NULL/blank)'
        WHEN {val} IN ({token_sql}) THEN 'Unknown cross street token'
        WHEN {val} IN ('0', '00', '000', 'NIL') THEN 'Default/impossible cross street value'
        ELSE 'Named cross street'
    END"""

loc = category_expr("cross_street_name")
facts_by_plan = {1: [], 2: []}

def add(fact, value):
    for rows in facts_by_plan.values():
        rows.append((fact, value))

first_year, last_year = min(complete_years), max(complete_years)
add("Complete calendar years used", f"{first_year}-{last_year}; {len(complete_years)} years")
add("Rows missing crash_date (cannot be assigned a plan year)", str(con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]))
add("Partial or non-full years excluded (observed endpoint dates and rows)", "; ".join(f"{y}: {f} to {l}, {n} rows" for y, f, l, n in partial) or "None")
add("Crash-date coverage by year (year: first date to last date; rows)", "; ".join(f"{y}: {f} to {l}; {n}" for y, n, f, l in years))

for year, count, first_date, last_date in years:
    add(f"Rows dated {year} (before completeness filter)", str(count))

population_query = f"""
    SELECT COUNT(*) AS total,
           COUNT(*) FILTER (WHERE number_of_persons_injured IS NOT NULL AND number_of_persons_killed IS NOT NULL) AS outcomes_present,
           COUNT(*) FILTER (WHERE number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL) AS outcome_missing,
           COUNT(*) FILTER (WHERE {loc} = 'No cross street recorded (NULL/blank)') AS location_null_blank,
           COUNT(*) FILTER (WHERE {loc} = 'Unknown cross street token') AS location_unknown,
           COUNT(*) FILTER (WHERE {loc} = 'Default/impossible cross street value') AS location_default,
           COUNT(*) FILTER (WHERE {loc} = 'Named cross street') AS location_named
    FROM crashes
    WHERE crash_date IS NOT NULL AND EXTRACT(YEAR FROM crash_date)::INTEGER IN ({year_sql})
"""
total, present, outcome_missing, loc_nb, loc_unknown, loc_default, loc_named = con.execute(population_query).fetchone()
add("Eligible-year crash rows before injury/death or location handling", str(total))
add("Eligible-year rows with both injury and death counts present", str(present))
add("Eligible-year rows missing number_of_persons_injured or number_of_persons_killed (missingness only)", str(outcome_missing))
add("Eligible-year rows missing number_of_persons_injured (missingness only)", str(con.execute(f"SELECT COUNT(*) FROM crashes WHERE crash_date IS NOT NULL AND EXTRACT(YEAR FROM crash_date)::INTEGER IN ({year_sql}) AND number_of_persons_injured IS NULL").fetchone()[0]))
add("Eligible-year rows missing number_of_persons_killed (missingness only)", str(con.execute(f"SELECT COUNT(*) FROM crashes WHERE crash_date IS NOT NULL AND EXTRACT(YEAR FROM crash_date)::INTEGER IN ({year_sql}) AND number_of_persons_killed IS NULL").fetchone()[0]))
add("Eligible-year rows with cross_street_name NULL or blank", str(loc_nb))
add("Eligible-year rows with cross_street_name unknown token", str(loc_unknown))
add("Eligible-year rows with cross_street_name default/impossible value", str(loc_default))
add("Eligible-year rows with named cross_street_name", str(loc_named))

for year in complete_years:
    row = con.execute(f"""
        SELECT COUNT(*) AS n,
               COUNT(*) FILTER (WHERE number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL) AS outcome_missing,
               COUNT(*) FILTER (WHERE {loc} = 'No cross street recorded (NULL/blank)') AS loc_null_blank,
               COUNT(*) FILTER (WHERE {loc} = 'Unknown cross street token') AS loc_unknown,
               COUNT(*) FILTER (WHERE {loc} = 'Default/impossible cross street value') AS loc_default,
               COUNT(*) FILTER (WHERE {loc} = 'Named cross street') AS loc_named
        FROM crashes WHERE EXTRACT(YEAR FROM crash_date)::INTEGER = {year}
    """).fetchone()
    n, om, nb, un, de, named = row
    missing_injured = con.execute(f"SELECT COUNT(*) FROM crashes WHERE EXTRACT(YEAR FROM crash_date)::INTEGER = {year} AND number_of_persons_injured IS NULL").fetchone()[0]
    missing_killed = con.execute(f"SELECT COUNT(*) FROM crashes WHERE EXTRACT(YEAR FROM crash_date)::INTEGER = {year} AND number_of_persons_killed IS NULL").fetchone()[0]
    for plan in (1, 2):
        facts_by_plan[plan].extend([
            (f"{year} eligible-year rows with outcomes missing (count only)", str(om)),
            (f"{year} rows missing number_of_persons_injured (missingness only)", str(missing_injured)),
            (f"{year} rows missing number_of_persons_killed (missingness only)", str(missing_killed)),
            (f"{year} location category: named cross street (rows)", str(named)),
            (f"{year} location category: NULL/blank cross street (rows)", str(nb)),
            (f"{year} location category: unknown cross street token (rows)", str(un)),
            (f"{year} location category: default/impossible cross street (rows)", str(de)),
            (f"{year} location NULL/blank share of eligible-year rows", f"{nb / n:.6f}"),
            (f"{year} location unknown-token share of eligible-year rows", f"{un / n:.6f}"),
            (f"{year} location default/impossible share of eligible-year rows", f"{de / n:.6f}"),
            (f"{year} cross_street_name missing/unknown/default share", f"{(nb + un + de) / n:.6f}"),
        ])

# Data-check facts for the revised common-recording window selected after seeing
# the initial per-year shift: 2017-2024. These remain checks, not outcomes.
final_years = list(range(2017, 2025))
final_sql = ",".join(str(y) for y in final_years)
final_n = con.execute(f"SELECT COUNT(*) FROM crashes WHERE EXTRACT(YEAR FROM crash_date)::INTEGER IN ({final_sql})").fetchone()[0]
for plan in (1, 2):
    facts_by_plan[plan].extend([
        ("Final planned years", "2017-2024 (complete calendar years)"),
        ("Final planned population rows before outcome/location exclusions", str(final_n)),
        ("Final plan rows missing number_of_persons_injured (missingness only)", str(con.execute(f"SELECT COUNT(*) FROM crashes WHERE EXTRACT(YEAR FROM crash_date)::INTEGER IN ({final_sql}) AND number_of_persons_injured IS NULL").fetchone()[0])),
        ("Final plan rows missing number_of_persons_killed (missingness only)", str(con.execute(f"SELECT COUNT(*) FROM crashes WHERE EXTRACT(YEAR FROM crash_date)::INTEGER IN ({final_sql}) AND number_of_persons_killed IS NULL").fetchone()[0])),
        ("Final plan rows missing either injury or death count (missingness only)", str(con.execute(f"SELECT COUNT(*) FROM crashes WHERE EXTRACT(YEAR FROM crash_date)::INTEGER IN ({final_sql}) AND (number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL)").fetchone()[0])),
    ])
    final_location = con.execute(f"""
        SELECT {loc} AS category, COUNT(*) AS rows
        FROM crashes WHERE EXTRACT(YEAR FROM crash_date)::INTEGER IN ({final_sql})
        GROUP BY 1 ORDER BY 1
    """).fetchall()
    for category, count in final_location:
        facts_by_plan[plan].append((f"Final plan cross_street_name category rows: {category}", str(count)))
    for year in final_years:
        count = con.execute(f"SELECT COUNT(*) FROM crashes WHERE EXTRACT(YEAR FROM crash_date)::INTEGER = {year}").fetchone()[0]
        facts_by_plan[plan].append((f"Final plan population rows in {year}", str(count)))
        usable = con.execute(f"""
            SELECT {loc} AS category, COUNT(*) AS rows
            FROM crashes
            WHERE EXTRACT(YEAR FROM crash_date)::INTEGER = {year}
              AND number_of_persons_injured IS NOT NULL
              AND number_of_persons_killed IS NOT NULL
              AND {loc} IN ('Named cross street', 'No cross street recorded (NULL/blank)')
            GROUP BY 1
        """).fetchall()
        for category, group_rows in usable:
            facts_by_plan[plan].append((f"Final plan usable denominator rows in {year}: {category}", str(group_rows)))

for plan in (1, 2):
    with (OUT / f"check_{plan}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts_by_plan[plan])

print(f"Complete years: {first_year}-{last_year}; partial/non-full years: {partial}")
print(f"Eligible-year rows={total}; outcomes present={present}; outcomes missing={outcome_missing}")
print(f"Cross street categories: named={loc_named}, null/blank={loc_nb}, unknown={loc_unknown}, default={loc_default}")
