import csv
from pathlib import Path

import duckdb


DATA = Path("data/crashes.parquet")
OUT = Path("out")
VEHICLE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]

con = duckdb.connect()
con.execute("CREATE VIEW crashes AS SELECT crash_date, number_of_persons_killed, " + ", ".join(VEHICLE_COLS) + f" FROM read_parquet('{DATA.as_posix()}')")
truck_expr = " OR ".join(f"upper(trim(coalesce({c}, ''))) LIKE '%TRUCK%'" for c in VEHICLE_COLS)
base = con.execute("SELECT min(crash_date), max(crash_date), count(*) FROM crashes").fetchone()
first_date, last_date, all_rows = base
years = list(range(2013, 2026))
con.execute("CREATE VIEW dated AS SELECT *, year(crash_date) AS yr FROM crashes WHERE crash_date IS NOT NULL")
con.execute(f"CREATE VIEW truck_rows AS SELECT * FROM dated WHERE {truck_expr}")

for option_id in (1, 2, 3):
    facts = []

    def add(fact, value):
        facts.append((fact, str(value)))

    add("file rows with nonmissing crash_date", con.execute("SELECT count(*) FROM dated").fetchone()[0])
    add("file minimum crash_date", first_date)
    add("file maximum crash_date", last_date)
    add("file rows with missing crash_date", all_rows - con.execute("SELECT count(*) FROM dated").fetchone()[0])
    for year in (first_date.year, last_date.year):
        bounds = con.execute("SELECT min(crash_date), max(crash_date) FROM dated WHERE yr = ?", [year]).fetchone()
        add(f"boundary year {year}: observed date bounds outside final analysis period", f"{bounds[0]} through {bounds[1]}")
        add(f"boundary year {year}: observed dates span Jan 1 through Dec 31 (not proof of source completeness)", bounds[0].month == 1 and bounds[0].day == 1 and bounds[1].month == 12 and bounds[1].day == 31)
    for year in years:
        count = con.execute("SELECT count(*) FROM dated WHERE yr = ?", [year]).fetchone()[0]
        bounds = con.execute("SELECT min(crash_date), max(crash_date) FROM dated WHERE yr = ?", [year]).fetchone()
        add(f"year {year}: rows in plan's calendar-year scope", count)
        add(f"year {year}: observed date bounds", f"{bounds[0]} through {bounds[1]}")

    for col in VEHICLE_COLS:
        missing_expr = f"{col} IS NULL OR trim({col}) = '' OR upper(trim({col})) IN ('UNKNOWN','UNSPECIFIED','NOT KNOWN','N/A','NA','NONE','NULL')"
        miss_count = con.execute(f"SELECT count(*) FROM dated WHERE yr BETWEEN 2013 AND 2025 AND ({missing_expr})").fetchone()[0]
        # Blank/unknown/default labels can hide a truck, while a type outside the
        # literal TRUCK rule is not treated as a truck by this analysis.
        add(f"{col}: rows with NULL/blank/unknown-style values in 2013-2025, before truck filter", miss_count)
        for token in ("UNKNOWN", "UNSPECIFIED", "OTHER", "0"):
            n = con.execute(f"SELECT count(*) FROM dated WHERE yr BETWEEN 2013 AND 2025 AND upper(trim(coalesce({col},''))) = ?", [token]).fetchone()[0]
            if n:
                add(f"{col}: exact token {token} rows in 2013-2025 before truck filter (OTHER is a label; 0 may be a default)", n)

    for year in years:
        population_n = con.execute("SELECT count(*) FROM truck_rows WHERE yr = ? AND number_of_persons_killed IS NOT NULL", [year]).fetchone()[0]
        add(f"year {year}: rows in final plan population", population_n)

    truck_n = con.execute("SELECT count(*) FROM truck_rows WHERE yr BETWEEN 2013 AND 2025").fetchone()[0]
    missing_killed = con.execute("SELECT count(*) FROM truck_rows WHERE yr BETWEEN 2013 AND 2025 AND number_of_persons_killed IS NULL").fetchone()[0]
    add("truck-labeled crashes in final analysis years (used to scope outcome missingness)", truck_n)
    add("number_of_persons_killed missing in truck-labeled crashes in final analysis years", missing_killed)
    for year in years:
        missing_y = con.execute("SELECT count(*) FROM truck_rows WHERE yr = ? AND number_of_persons_killed IS NULL", [year]).fetchone()[0]
        add(f"year {year}: number_of_persons_killed missing in truck-labeled crashes", missing_y)

    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
