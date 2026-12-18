import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = ("", "unknown", "unspecified", "not known", "not reported", "n/a", "na", "null", "none", "-", "0", ".", "?")


def scalar(con, query):
    return con.execute(query).fetchone()[0]


def main():
    con = duckdb.connect()
    con.execute("CREATE VIEW crashes AS SELECT crash_date, number_of_persons_killed, " + ", ".join(VEHICLE_COLUMNS) + f" FROM read_parquet('{DATA.as_posix()}')")
    facts = []

    null_dates = scalar(con, "SELECT count(*) FROM crashes WHERE crash_date IS NULL")
    facts.append(("Rows with missing crash_date (cannot be assigned to a year)", null_dates))
    coverage = con.execute("SELECT min(crash_date), max(crash_date) FROM crashes WHERE crash_date IS NOT NULL").fetchone()
    facts.append(("Date coverage across rows with usable crash_date", f"{coverage[0]} through {coverage[1]}"))

    years = [row[0] for row in con.execute("SELECT DISTINCT year(crash_date) AS yr FROM crashes WHERE crash_date IS NOT NULL ORDER BY yr").fetchall()]
    for year in years:
        year_condition = f"crash_date >= DATE '{year}-01-01' AND crash_date < DATE '{year + 1}-01-01'"
        count, first_day, last_day = con.execute(
            f"SELECT count(*), min(crash_date), max(crash_date) FROM crashes WHERE {year_condition}"
        ).fetchone()
        partial = first_day != con.execute(f"SELECT DATE '{year}-01-01'").fetchone()[0] or last_day != con.execute(f"SELECT DATE '{year}-12-31'").fetchone()[0]
        facts.append((f"Rows with usable crash_date in {year}", count))
        facts.append((f"Date coverage within {year}", f"{first_day} through {last_day}; {'partial' if partial else 'spans Jan 1–Dec 31'}"))

        for col in VEHICLE_COLUMNS:
            bad_count = scalar(
                con,
                f"SELECT count(*) FROM crashes WHERE {year_condition} AND ("
                f"{col} IS NULL OR lower(trim(CAST({col} AS VARCHAR))) IN {UNKNOWN} OR "
                f"regexp_matches(lower(trim(CAST({col} AS VARCHAR))), '^(unk|ukn|unkn|unkno|unknow|unkow|unl)([^a-z].*)?$'))",
            )
            facts.append((f"Rows in {year} where {col} is NULL, blank, or an unknown/default marker", bad_count))
            facts.append((f"Whether impossible values in {col} can be objectively counted in {year}", "No: free-text values and no controlled vehicle-code reference list"))

        truck_condition = " OR ".join(
            f"(lower(trim(coalesce(CAST({col} AS VARCHAR), ''))) LIKE '%truck%')" for col in VEHICLE_COLUMNS
        )
        truck_rows = scalar(con, f"SELECT count(*) FROM crashes WHERE {year_condition} AND ({truck_condition})")
        all_missing_killed = scalar(
            con,
            f"SELECT count(*) FROM crashes WHERE {year_condition} AND number_of_persons_killed IS NULL",
        )
        truck_missing_killed = scalar(
            con,
            f"SELECT count(*) FROM crashes WHERE {year_condition} AND ({truck_condition}) AND number_of_persons_killed IS NULL",
        )
        facts.append((f"Truck-coded crash rows in {year} (any vehicle type slot contains TRUCK)", truck_rows))
        facts.append((f"Rows in {year} with missing number_of_persons_killed before the truck filter", all_missing_killed))
        facts.append((f"Truck-coded rows in {year} with missing number_of_persons_killed", truck_missing_killed))

    for framing_id in (1, 2):
        path = OUT / f"check_{framing_id}.csv"
        with path.open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(("fact", "value"))
            writer.writerows(facts)


if __name__ == "__main__":
    main()
