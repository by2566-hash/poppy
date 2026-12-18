import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
DATA = (ROOT / "data" / "crashes.parquet").as_posix()
OUT = Path(__file__).resolve().parent
YEARS = (2024, 2025)


def write_facts(framing_id, facts):
    with (OUT / f"check_{framing_id}.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)


con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{DATA}')")
date_range = "crash_date >= DATE '2024-01-01' AND crash_date < DATE '2026-01-01'"

for framing_id in (1, 2):
    facts = []
    rows = con.execute(
        f"""SELECT count(*) AS rows,
                   count(*) FILTER (WHERE crash_date IS NULL) AS missing_date,
                   count(*) FILTER (WHERE crash_date = DATE '1900-01-01') AS default_date,
                   count(*) FILTER (WHERE borough IS NULL OR trim(borough) = ''
                       OR lower(trim(borough)) IN ('unknown', 'unspecified', 'not available', 'n/a', 'na', 'none')
                       OR upper(trim(borough)) NOT IN ('BRONX', 'BROOKLYN', 'MANHATTAN', 'QUEENS', 'STATEN ISLAND')) AS bad_borough
            FROM crashes WHERE {date_range}"""
    ).fetchone()
    facts.extend([
        ("Rows dated in planned years 2024-2025 before borough filter", rows[0]),
        ("Rows by year before borough filter", json.dumps(dict(con.execute(
            f"SELECT year(crash_date) AS year, count(*) AS rows FROM crashes WHERE {date_range} GROUP BY 1 ORDER BY 1"
        ).fetchall()), sort_keys=True)),
        ("crash_date missing among rows dated in planned years", rows[1]),
        ("crash_date at default date 1900-01-01 among rows dated in planned years", rows[2]),
        ("borough missing, unknown, or outside the five NYC borough names before borough filter", rows[3]),
    ])
    coverage = con.execute(
        f"""SELECT year(crash_date), min(crash_date), max(crash_date), count(DISTINCT month(crash_date))
            FROM crashes WHERE {date_range} GROUP BY 1 ORDER BY 1"""
    ).fetchall()
    facts.append(("Date coverage by planned year (year, first date, last date, distinct months represented)", json.dumps(coverage, default=str)))
    pop = con.execute(
        f"""SELECT year(crash_date), count(*)
            FROM crashes WHERE {date_range} AND upper(trim(borough)) = 'MANHATTAN'
            GROUP BY 1 ORDER BY 1"""
    ).fetchall()
    facts.append(("Manhattan borough-proxy population rows by year before injury outcome filter", json.dumps(pop)))
    if framing_id == 2:
        missing_injury = con.execute(
            f"""SELECT count(*) FROM crashes WHERE {date_range}
                AND upper(trim(borough)) = 'MANHATTAN'
                AND number_of_persons_injured IS NULL"""
        ).fetchone()[0]
        facts.append(("number_of_persons_injured missing in Manhattan borough-proxy population", missing_injury))
        known_injury_rows = con.execute(
            f"""SELECT year(crash_date), count(*) FROM crashes WHERE {date_range}
                AND upper(trim(borough)) = 'MANHATTAN'
                AND number_of_persons_injured IS NOT NULL
                GROUP BY 1 ORDER BY 1"""
        ).fetchall()
        facts.append(("Injury-reporting analysis-base rows by year (Manhattan, nonmissing injury field)", json.dumps(known_injury_rows)))
    write_facts(framing_id, facts)

con.close()
