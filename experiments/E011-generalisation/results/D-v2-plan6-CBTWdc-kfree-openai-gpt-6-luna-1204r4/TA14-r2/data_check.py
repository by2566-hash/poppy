from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
PARQUET = (ROOT / "data" / "crashes.parquet").as_posix()
VEHICLE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN_SQL = "('', 'UNKNOWN', 'UNSPECIFIED', 'N/A', 'NA', 'NONE', 'NULL')"


def scalar(con, query):
    return con.execute(query).fetchone()[0]


def main():
    con = duckdb.connect()
    con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{PARQUET}')")
    cols = ["crash_date", "number_of_persons_killed", *VEHICLE_COLS]
    select = ", ".join(f'"{c}"' for c in cols)
    con.execute(f"CREATE TEMP VIEW checked AS SELECT {select} FROM crashes")
    vehicle_exprs = [
        f"(upper(trim(coalesce(cast(\"{c}\" as varchar), ''))) LIKE '%TRUCK%')"
        for c in VEHICLE_COLS
    ]
    any_truck = " OR ".join(vehicle_exprs)
    con.execute(
        f"""CREATE TEMP VIEW classified AS
        SELECT *, CASE WHEN {any_truck} THEN 'truck identified'
          ELSE 'no recorded truck match' END AS truck_status,
          year(crash_date) AS yr
        FROM checked WHERE crash_date IS NOT NULL"""
    )
    facts_by_id = {}

    for plan_id in (1, 2, 3):
        facts = []

        def add(fact, value):
            facts.append({"fact": fact, "value": str(value)})

        total_null_dates = scalar(con, "SELECT count(*) FROM checked WHERE crash_date IS NULL")
        add("Rows with missing crash_date (outside all year groupings)", total_null_dates)
        year_rows = con.execute(
            "SELECT yr, count(*) n, min(crash_date) first_date, max(crash_date) last_date FROM classified GROUP BY yr ORDER BY yr"
        ).fetchdf()
        add("Years represented; valid-date rows and observed date span", "; ".join(f"{int(r.yr)}: {int(r.n)} rows ({r.first_date} to {r.last_date})" for r in year_rows.itertuples()))
        if len(year_rows):
            first = pd.Timestamp(year_rows.iloc[0]["first_date"])
            last = pd.Timestamp(year_rows.iloc[-1]["last_date"])
            add("Observed date span and partial years", f"{first.date()} through {last.date()}; partial endpoint years: {first.year} begins on {first.date()}, {last.year} ends on {last.date()}; interior years have observed date spans listed above")

        population_where = "TRUE" if plan_id == 1 else "truck_status = 'truck identified'"
        pop_by_year = con.execute(
            f"SELECT yr, count(*) n FROM classified WHERE {population_where} GROUP BY yr ORDER BY yr"
        ).fetchall()
        add("Population rows by year (no fatality outcomes counted)", "; ".join(f"{y}: {n}" for y, n in pop_by_year))
        add("Total rows in plan population (no fatality outcomes counted)", scalar(con, f"SELECT count(*) FROM classified WHERE {population_where}"))
        if plan_id == 2:
            known_by_year = con.execute(
                "SELECT yr, count(*) FROM classified WHERE truck_status = 'truck identified' AND number_of_persons_killed IS NOT NULL GROUP BY yr ORDER BY yr"
            ).fetchall()
            add("Final fatal-share denominator rows by year (truck identified, killed count known)", "; ".join(f"{y}: {n}" for y, n in known_by_year))
            add("Total final fatal-share denominator rows", scalar(con, "SELECT count(*) FROM classified WHERE truck_status = 'truck identified' AND number_of_persons_killed IS NOT NULL"))

        # The vehicle-type fields are checked on every valid-date row before the truck filter.
        for col in VEHICLE_COLS:
            missing_condition = f"\"{col}\" IS NULL OR trim(cast(\"{col}\" as varchar)) = '' OR upper(trim(cast(\"{col}\" as varchar))) IN {UNKNOWN_SQL}"
            miss_n = scalar(con, f"SELECT count(*) FROM classified WHERE {missing_condition}")
            base_n = scalar(con, "SELECT count(*) FROM classified")
            add(f"{col}: missing/unknown/sentinel rows before truck filter", f"{miss_n} / {base_n} ({(miss_n / base_n * 100 if base_n else 0):.3f}%)")
            for yr, n, miss in con.execute(
                f"SELECT yr, count(*), count(*) FILTER (WHERE {missing_condition}) FROM classified GROUP BY yr ORDER BY yr"
            ).fetchall():
                add(f"{col}: {yr} missing/unknown/sentinel share before truck filter", f"{miss} / {n} ({(miss / n * 100 if n else 0):.3f}%)")
            other_condition = f"upper(trim(cast(\"{col}\" as varchar))) = 'OTHER'"
            other_n = scalar(con, f"SELECT count(*) FROM classified WHERE {other_condition}")
            add(f"{col}: rows carrying OTHER (retained as a recorded value)", other_n)
            for yr, n, total in con.execute(
                f"SELECT yr, count(*) FILTER (WHERE {other_condition}), count(*) FROM classified GROUP BY yr ORDER BY yr"
            ).fetchall():
                add(f"{col}: {yr} OTHER share (retained as a recorded value)", f"{n} / {total} ({(n / total * 100 if total else 0):.3f}%)")

        status_rows = con.execute(
            "SELECT yr, truck_status, count(*) FROM classified GROUP BY yr, truck_status ORDER BY yr, truck_status"
        ).fetchall()
        for yr, status, n in status_rows:
            add(f"Truck-status group count, {yr}, {status}", n)
        status_totals = con.execute(
            "SELECT truck_status, count(*) FROM classified GROUP BY truck_status ORDER BY truck_status"
        ).fetchall()
        for status, n in status_totals:
            add(f"Truck-status group count, all years, {status}", n)
        for col in VEHICLE_COLS:
            for yr, value, n in con.execute(
                f"SELECT yr, trim(cast(\"{col}\" as varchar)), count(*) FROM classified WHERE upper(trim(cast(\"{col}\" as varchar))) LIKE '%TRUCK%' GROUP BY yr, trim(cast(\"{col}\" as varchar)) ORDER BY yr, 2"
            ).fetchall():
                add(f"{col}: selected truck value {value!r}, {yr}", n)

        # Person-killed is checked only for missingness; never tabulate its outcome values here.
        killed_where = "TRUE" if plan_id == 1 else population_where
        killed_n = scalar(con, f"SELECT count(*) FROM classified WHERE {killed_where}")
        killed_missing = scalar(con, f"SELECT count(*) FROM classified WHERE {killed_where} AND number_of_persons_killed IS NULL")
        add("number_of_persons_killed: missing rows in check population", f"{killed_missing} / {killed_n} ({(killed_missing / killed_n * 100 if killed_n else 0):.3f}%)")
        for yr, n, miss in con.execute(
            f"SELECT yr, count(*), count(*) FILTER (WHERE number_of_persons_killed IS NULL) FROM classified WHERE {killed_where} GROUP BY yr ORDER BY yr"
        ).fetchall():
            add(f"number_of_persons_killed: {yr} missing rows in check population", f"{miss} / {n} ({(miss / n * 100 if n else 0):.3f}%)")
        truck_missing_n = scalar(con, "SELECT count(*) FROM classified WHERE truck_status = 'truck identified' AND number_of_persons_killed IS NULL")
        truck_rows_n = scalar(con, "SELECT count(*) FROM classified WHERE truck_status = 'truck identified'")
        add("number_of_persons_killed: missing rows among identified-truck crashes", f"{truck_missing_n} / {truck_rows_n} ({(truck_missing_n / truck_rows_n * 100 if truck_rows_n else 0):.3f}%)")
        for yr, n, miss in con.execute(
            "SELECT yr, count(*), count(*) FILTER (WHERE number_of_persons_killed IS NULL) FROM classified WHERE truck_status = 'truck identified' GROUP BY yr ORDER BY yr"
        ).fetchall():
            add(f"number_of_persons_killed: {yr} missing rows among identified-truck crashes", f"{miss} / {n} ({(miss / n * 100 if n else 0):.3f}%)")

        pd.DataFrame(facts, columns=["fact", "value"]).to_csv(OUT / f"check_{plan_id}.csv", index=False)
        facts_by_id[plan_id] = facts
    con.close()


if __name__ == "__main__":
    main()
