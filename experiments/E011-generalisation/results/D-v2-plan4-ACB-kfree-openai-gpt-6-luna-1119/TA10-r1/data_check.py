import csv
from pathlib import Path

import duckdb


DATA = Path("data/crashes.parquet")
OUT = Path("out")
vehicle_columns = [f"vehicle_type_code{i}" for i in range(1, 6)]
first_final_year = 2013
last_final_year = 2025

con = duckdb.connect()
data_path = str(DATA).replace("'", "''")
con.execute("CREATE VIEW crashes AS SELECT crash_date, " + ", ".join(vehicle_columns) + f" FROM read_parquet('{data_path}')")

facts = []
def add(fact, value):
    facts.append((fact, str(value)))

missing_dates = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
add("Rows with missing crash_date (excluded because no year can be assigned)", missing_dates)

years = con.execute("""
    SELECT year(crash_date) AS year, count(*) AS rows,
           min(crash_date) AS first_date, max(crash_date) AS last_date
    FROM crashes WHERE crash_date IS NOT NULL
    GROUP BY year ORDER BY year
""").fetchall()
add("Number of calendar years represented by valid crash_date", len(years))
for year, rows, first_date, last_date in years:
    add(f"Rows in {year} (all valid-date crash records in planned population)", rows)
    add(f"Date coverage in {year} (first to last observed date)", f"{first_date} through {last_date}; partial year: {first_date.month != 1 or first_date.day != 1 or last_date.month != 12 or last_date.day != 31}")

for column in vehicle_columns:
    col = '"' + column + '"'
    record = con.execute(f"""
        SELECT
          count(*) FILTER (WHERE {col} IS NULL OR trim({col}) = '' OR upper(trim({col})) IN ('UNKNOWN','UNK','UNKN','UNSPECIFIED','NOT SPECIFIED','N/A','NA','NONE','NULL')),
          count(*) FILTER (WHERE upper(trim({col})) IN ('OTHER','OTHER VEHICLE','UNKNOWN','UNK','UNKN','UNSPECIFIED','NOT SPECIFIED','N/A','NA','NONE','NULL'))
        FROM crashes WHERE crash_date >= DATE '{first_final_year}-01-01' AND crash_date <= DATE '{last_final_year}-12-31'
    """).fetchone()
    add(f"{column}: missing/unknown/blank rows in planned years before motorcycle filter", record[0])
    add(f"{column}: default/generic rows (including OTHER and unknown markers) in planned years before motorcycle filter", record[1])

all_missing = " AND ".join(
    f'("{column}" IS NULL OR trim("{column}") = \'\' OR upper(trim("{column}")) IN (\'UNKNOWN\',\'UNK\',\'UNKN\',\'UNSPECIFIED\',\'NOT SPECIFIED\',\'N/A\',\'NA\',\'NONE\',\'NULL\',\'OTHER\',\'OTHER VEHICLE\'))'
    for column in vehicle_columns
)
all_missing_count = con.execute(f"SELECT count(*) FROM crashes WHERE crash_date >= DATE '{first_final_year}-01-01' AND crash_date <= DATE '{last_final_year}-12-31' AND {all_missing}").fetchone()[0]
add(f"Rows in final plan years {first_final_year}-{last_final_year} with all five vehicle type fields missing/unknown/blank or generic OTHER (motorcycle status unclassifiable)", all_missing_count)
add("Vehicle type impossible-value check", "Not assessable from the supplied schema alone; no valid-code dictionary is provided")

with (OUT / "check_1.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)
with (OUT / "check_2.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)

print(f"Saved data checks for {len(years)} valid-date years; {len(facts)} facts per check file")
