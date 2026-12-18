import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
SOURCE = (ROOT / "data" / "crashes.parquet").as_posix().replace("'", "''")
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = "'UNKNOWN','UNKNOWN VEHICLE','UNKNOWN/OTHER','UNSPECIFIED','UNK','UNKN','N/A','NA','NONE','NULL','NOT REPORTED','NOT KNOWN','NOT APPLICABLE','NO DATA','0','-','?'"


def main():
    con = duckdb.connect()
    con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{SOURCE}')")
    date_filter = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
    target_expr = " OR ".join(
        f"UPPER(TRIM(COALESCE({col}, ''))) IN ('TAXI','PASSENGER VEHICLE')"
        for col in VEHICLE_COLUMNS
    )
    taxi_expr = " OR ".join(
        f"UPPER(TRIM(COALESCE({col}, ''))) = 'TAXI'" for col in VEHICLE_COLUMNS
    )
    passenger_expr = " OR ".join(
        f"UPPER(TRIM(COALESCE({col}, ''))) = 'PASSENGER VEHICLE'" for col in VEHICLE_COLUMNS
    )
    con.execute(
        f"CREATE TEMP VIEW period_rows AS SELECT * FROM crashes WHERE {date_filter}"
    )
    con.execute(
        f"CREATE TEMP VIEW candidate_rows AS SELECT * FROM period_rows WHERE {target_expr}"
    )
    con.execute("""
        CREATE TEMP VIEW final_period_rows AS
        SELECT * FROM period_rows
        WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2017-01-01'
    """)
    con.execute(f"CREATE TEMP VIEW final_candidate_rows AS SELECT * FROM final_period_rows WHERE {target_expr}")

    for plan_id, outcomes in ((1, ["number_of_persons_injured", "number_of_persons_killed"]),
                              (2, ["number_of_persons_injured"])):
        facts = []

        def add(fact, value):
            facts.append((fact, str(value)))

        period_count = con.execute("SELECT COUNT(*) FROM period_rows").fetchone()[0]
        candidate_count = con.execute("SELECT COUNT(*) FROM candidate_rows").fetchone()[0]
        add("crashes in 2013-2025 date range before vehicle-class filter", period_count)
        add("candidate crashes in plan population (at least one exact normalized TAXI or PASSENGER VEHICLE code)", candidate_count)
        add("final-period 2013-2016 crashes before vehicle-class filter", con.execute("SELECT COUNT(*) FROM final_period_rows").fetchone()[0])
        add("final-period 2013-2016 candidate crashes (at least one exact normalized TAXI or PASSENGER VEHICLE code)", con.execute("SELECT COUNT(*) FROM final_candidate_rows").fetchone()[0])
        if "number_of_persons_killed" in outcomes:
            outcome_missing = con.execute("""
                SELECT COUNT(*) FROM candidate_rows
                WHERE number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL
            """).fetchone()[0]
            add("candidate rows missing either person-injury or person-death outcome (count only)", outcome_missing)
            final_missing = con.execute("""
                SELECT COUNT(*) FROM final_candidate_rows
                WHERE number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL
            """).fetchone()[0]
            add("final-period candidate rows missing either person-injury or person-death outcome (count only)", final_missing)
        
        years = con.execute("""
            SELECT year(crash_date) AS year, COUNT(*) AS all_crashes,
                   COUNT(*) FILTER (WHERE """ + target_expr + """) AS candidate_crashes,
                   COUNT(*) FILTER (WHERE """ + taxi_expr + """) AS taxi_crashes,
                   COUNT(*) FILTER (WHERE """ + passenger_expr + """) AS passenger_vehicle_crashes,
                   MIN(crash_date) AS first_date, MAX(crash_date) AS last_date
            FROM period_rows GROUP BY year ORDER BY year
        """).fetchall()
        for year, all_count, cand_count, taxi_count, passenger_count, first_date, last_date in years:
            add(f"{year} crashes in date range before vehicle-class filter", all_count)
            add(f"{year} candidate crashes in plan population", cand_count)
            add(f"{year} crashes with exact normalized TAXI code", taxi_count)
            add(f"{year} crashes with exact normalized PASSENGER VEHICLE code", passenger_count)
            add(f"{year} date coverage", f"{first_date} through {last_date}; partial year={first_date.year != year or first_date.month != 1 or first_date.day != 1 or last_date.year != year or last_date.month != 12 or last_date.day != 31}")

        for col in outcomes:
            final_missing = con.execute(f"SELECT COUNT(*) FROM final_candidate_rows WHERE {col} IS NULL").fetchone()[0]
            add(f"final-period {col} missing among candidate rows (count only)", final_missing)
            per_year_missing = con.execute(f"""
                SELECT year(crash_date), COUNT(*) FROM final_candidate_rows
                WHERE {col} IS NULL GROUP BY year(crash_date) ORDER BY year(crash_date)
            """).fetchall()
            for year, missing_count in per_year_missing:
                add(f"{year} final-period {col} missing among candidate rows (count only)", missing_count)

        date_nulls = con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
        add("crash_date missing in any form among period rows", 0)
        add("crash_date NULL in file (outside period_rows; cannot assign a year)", date_nulls)

        for col in VEHICLE_COLUMNS:
            counts = con.execute(f"""
                SELECT COUNT(*) FILTER (WHERE {col} IS NULL OR TRIM({col}) = '') AS blank_or_null,
                       COUNT(*) FILTER (WHERE UPPER(TRIM(COALESCE({col},''))) IN ({UNKNOWN})) AS unknown_or_default
                FROM period_rows
            """).fetchone()
            add(f"{col} NULL/empty among all rows in planned years before filter", counts[0])
            add(f"{col} unknown/default token among all rows in planned years before filter", counts[1])

        for col in outcomes:
            missing = con.execute(f"SELECT COUNT(*) FROM candidate_rows WHERE {col} IS NULL").fetchone()[0]
            add(f"{col} missing among candidate population rows (count only)", missing)

        with (OUT / f"check_{plan_id}.csv").open("w", newline="") as fp:
            writer = csv.writer(fp)
            writer.writerow(["fact", "value"])
            writer.writerows(facts)

    con.close()


if __name__ == "__main__":
    main()
