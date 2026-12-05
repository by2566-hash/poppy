import csv
import duckdb


DATA = "./data/crashes.parquet"
COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = "('UNKNOWN', 'UNKN', 'UNSPECIFIED', 'N/A', 'NA', 'NONE', 'NULL', 'NOT PROVIDED', 'NOT KNOWN')"
informative_conditions = [
    f"({c} IS NOT NULL AND trim({c}) <> '' AND upper(trim({c})) NOT IN {UNKNOWN} AND regexp_matches(trim({c}), '[A-Za-z]'))"
    for c in COLUMNS
]
informative = " OR ".join(informative_conditions)
bus = " OR ".join(f"contains(upper(trim(coalesce({c}, ''))), 'BUS')" for c in COLUMNS)
con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, {', '.join(COLUMNS)} FROM read_parquet('{DATA}')")

facts = []
total, missing_date = con.execute(
    "SELECT count(*), count(*) FILTER (WHERE crash_date IS NULL) FROM crashes"
).fetchone()
facts.extend([
    ("all_file_rows", total),
    ("rows_missing_crash_date_excluded_from_yearly_plans", missing_date),
    ("rows_with_usable_crash_date", total - missing_date),
])

years = con.execute(
    f"""SELECT year(crash_date), count(*), count(*) FILTER (WHERE {informative}),
               count(*) FILTER (WHERE {bus}), min(crash_date), max(crash_date)
        FROM crashes WHERE crash_date IS NOT NULL GROUP BY 1 ORDER BY 1"""
).fetchall()
for year, all_rows, eligible, bus_rows, first_date, last_date in years:
    facts.extend([
        (f"year_{year}_all_dated_crash_rows", all_rows),
        (f"year_{year}_classifiable_population_rows", eligible),
        (f"year_{year}_bus_positive_rows", bus_rows),
        (f"year_{year}_first_crash_date", first_date),
        (f"year_{year}_last_crash_date", last_date),
        (f"year_{year}_partial_calendar_year", first_date.month != 1 or first_date.day != 1 or last_date.month != 12 or last_date.day != 31),
    ])

excluded = con.execute(
    f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND NOT ({informative})"
).fetchone()[0]
facts.append(("dated_rows_excluded_all_five_slots_blank_unknown_or_no_letter", excluded))
for column in COLUMNS:
    stats = con.execute(
        f"""SELECT
               count(*) FILTER (WHERE {column} IS NULL OR trim({column}) = '') AS blank,
               count(*) FILTER (WHERE upper(trim(coalesce({column}, ''))) IN {UNKNOWN}) AS unknown,
               count(*) FILTER (WHERE upper(trim(coalesce({column}, ''))) = '0') AS zero,
               count(*) FILTER (WHERE trim(coalesce({column}, '')) <> '' AND NOT regexp_matches(trim({column}), '[A-Za-z]')) AS no_letters,
               count(*) FILTER (WHERE upper(trim(coalesce({column}, ''))) IN ('OTHER', 'OTHER VEHICLE')) AS other
           FROM crashes WHERE crash_date IS NOT NULL AND {informative}"""
    ).fetchone()
    for label, value in zip(("blank", "unknown_token", "zero_sentinel", "no_letters", "other_default"), stats):
        facts.append((f"{column}_{label}_classifiable_population_rows", value))

with open("./out/check_3.csv", "w", newline="") as output:
    writer = csv.writer(output)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)
con.close()
