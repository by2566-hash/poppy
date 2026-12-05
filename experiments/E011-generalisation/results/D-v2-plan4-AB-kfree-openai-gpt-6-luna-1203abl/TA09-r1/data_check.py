import csv
from pathlib import Path

import duckdb


DATA = "data/crashes.parquet"
OUT = Path("out")
SLOTS = [f"vehicle_type_code{i}" for i in range(2, 6)]
MISSING = ("", "unknown", "unk", "unspecified", "not reported", "not stated", "n/a", "na", "none", "null", "-", "0")
FIRST_YEAR = 2013
LAST_YEAR = 2025

con = duckdb.connect()
con.execute("CREATE VIEW crashes AS SELECT crash_date, " + ", ".join(SLOTS) + f" FROM read_parquet('{DATA}')")
facts = []

def add(fact, value):
    facts.append((fact, value))


total = con.execute("SELECT count(*) FROM crashes").fetchone()[0]
date_missing = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
add("all_file_rows", total)
add("rows_with_missing_crash_date_excluded_from_annual_series", date_missing)
date_range = con.execute("SELECT min(crash_date), max(crash_date) FROM crashes WHERE crash_date IS NOT NULL").fetchone()
add("valid_crash_date_range", f"{date_range[0]} to {date_range[1]}")

year_rows = con.execute("""
    SELECT year(crash_date) AS yr, count(*) AS n, min(crash_date) AS first_date, max(crash_date) AS last_date,
           count(DISTINCT month(crash_date)) AS months_covered
    FROM crashes WHERE crash_date IS NOT NULL
    GROUP BY yr ORDER BY yr
""").fetchall()
for yr, n, first_date, last_date, months in year_rows:
    add(f"rows_year_{yr}", n)
    add(f"coverage_year_{yr}", f"{first_date} to {last_date}; {months}/12 distinct calendar months")

population_filter = f"crash_date >= DATE '{FIRST_YEAR}-01-01' AND crash_date < DATE '{LAST_YEAR + 1}-01-01'"
valid_n = con.execute(f"SELECT count(*) FROM crashes WHERE {population_filter}").fetchone()[0]
add("final_plan_years", f"{FIRST_YEAR}-{LAST_YEAR}")
add("rows_in_partial_years_excluded", con.execute(f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND NOT ({population_filter})").fetchone()[0])
add("rows_in_final_annual_population", valid_n)
for slot in SLOTS:
    quoted = f'"{slot}"'
    norm = f"lower(trim(coalesce({quoted}, '')))"
    nullish = "(" + " OR ".join([f"{quoted} IS NULL", f"{norm} IN ({', '.join(repr(x) for x in MISSING)})"]) + ")"
    missing_n = con.execute(f"SELECT count(*) FROM crashes WHERE {population_filter} AND {nullish}").fetchone()[0]
    add(f"{slot}_missing_or_placeholder_rows", missing_n)
    for sentinel in ("unknown", "unk", "unspecified", "not reported", "not stated", "n/a", "na", "none", "null", "-", "0"):
        count = con.execute(f"SELECT count(*) FROM crashes WHERE {population_filter} AND {norm} = ?", [sentinel]).fetchone()[0]
        if count:
            add(f"{slot}_sentinel_{sentinel}_rows", count)
    top = con.execute(f"""
        SELECT trim(cast({quoted} AS VARCHAR)) AS val, count(*) AS n
        FROM crashes WHERE {population_filter} AND NOT {nullish}
        GROUP BY val ORDER BY n DESC, val LIMIT 1
    """).fetchone()
    add(f"{slot}_most_frequent_nonmissing_value", f"{top[0]} ({top[1]} rows)" if top else "none")

slot_missing = [
    f"(\"{slot}\" IS NULL OR lower(trim(coalesce(\"{slot}\", ''))) IN ({', '.join(repr(x) for x in MISSING)}))"
    for slot in SLOTS
]
all_later_missing = " AND ".join(slot_missing)
any_later_missing = " OR ".join(slot_missing)
any_later_present = " OR ".join(f"NOT {expr}" for expr in slot_missing)
multi_n = con.execute(f"SELECT count(*) FROM crashes WHERE {population_filter} AND {any_later_present}").fetchone()[0]
none_n = valid_n - multi_n
add("rows_with_at_least_one_nonmissing_code_in_slots_2_to_5", multi_n)
add("rows_with_no_nonmissing_code_in_slots_2_to_5", none_n)
partial_slots_n = con.execute(f"""
    SELECT count(*) FROM crashes WHERE {population_filter}
      AND ({any_later_present}) AND ({any_later_missing})
""").fetchone()[0]
add("rows_with_some_but_not_all_slots_2_to_5_missing_or_placeholder", partial_slots_n)

for plan_id in (1, 2):
    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
