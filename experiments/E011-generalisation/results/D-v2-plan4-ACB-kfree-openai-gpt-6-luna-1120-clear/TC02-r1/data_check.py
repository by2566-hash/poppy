import csv
from pathlib import Path

import duckdb


DATA = Path("data/crashes.parquet")
OUT = Path("out")
YEARS = range(2013, 2026)


def write_check(option_id, con):
    facts = []
    total_date_missing = con.execute(
        f"SELECT count(*) FROM read_parquet('{DATA}') WHERE crash_date IS NULL"
    ).fetchone()[0]
    facts.append(("crash_date missing or impossible across file (year cannot be assigned)", total_date_missing))

    for year in YEARS:
        population_rows, date_min, date_max, death_missing = con.execute(
            f"""
            SELECT count(*), min(crash_date), max(crash_date),
                   count(*) FILTER (WHERE number_of_persons_killed IS NULL)
            FROM read_parquet('{DATA}')
            WHERE crash_date >= DATE '{year}-01-01'
              AND crash_date < DATE '{year + 1}-01-01'
            """
        ).fetchone()
        facts.append((f"{year} base population rows before fatality filter", population_rows))
        facts.append((f"{year} number_of_persons_killed missing in base population before fatality filter", death_missing))
        facts.append((f"{year} observed crash_date coverage within year (minimum to maximum)",
                      f"{date_min} to {date_max}" if date_min is not None else "no dated rows"))

    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)


def main():
    con = duckdb.connect()
    for option_id in (1, 2):
        write_check(option_id, con)
    con.close()


if __name__ == "__main__":
    main()
