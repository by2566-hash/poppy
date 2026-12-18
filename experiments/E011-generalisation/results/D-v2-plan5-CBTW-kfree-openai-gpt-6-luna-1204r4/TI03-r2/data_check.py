import csv
from pathlib import Path

import duckdb


OUT = Path("out")
PARQUET = "data/crashes.parquet"
con = duckdb.connect()


def write_facts(path, facts):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows({"fact": key, "value": value} for key, value in facts)


annual = con.execute(
    f"""
    SELECT year(crash_date)::INTEGER AS yr,
           count(*)::BIGINT AS rows,
           min(crash_date) AS first_date,
           max(crash_date) AS last_date
    FROM read_parquet('{PARQUET}')
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY yr ORDER BY yr
    """
).fetchall()
null_dates = con.execute(
    f"SELECT count(*) FROM read_parquet('{PARQUET}') WHERE crash_date IS NULL"
).fetchone()[0]
facts1 = [("population_rows_total", sum(row[1] for row in annual))]
facts1.append(("rows_with_missing_crash_date_excluded_year_unknown", null_dates))
for yr, rows, first, last in annual:
    facts1.extend(
        [
            (f"rows_{yr}", rows),
            (f"missing_crash_date_{yr}", 0),
            (f"missing_share_crash_date_{yr}", "0.00000000"),
            (f"crash_date_first_{yr}", first.isoformat()),
            (f"crash_date_last_{yr}", last.isoformat()),
            (f"year_group_value_{yr}_row_count", rows),
        ]
    )
write_facts(OUT / "check_1.csv", facts1)

annual_injuries = con.execute(
    f"""
    SELECT year(crash_date)::INTEGER AS yr,
           count(*)::BIGINT AS rows,
           count(*) FILTER (WHERE number_of_persons_injured IS NULL)::BIGINT AS missing_injured
    FROM read_parquet('{PARQUET}')
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY yr ORDER BY yr
    """
).fetchall()
facts2 = [("population_rows_total", sum(row[1] for row in annual_injuries))]
facts2.append(("rows_with_missing_crash_date_excluded_year_unknown", null_dates))
facts2.append(("rows_with_missing_number_of_persons_injured_total", sum(row[2] for row in annual_injuries)))
for yr, rows, missing in annual_injuries:
    facts2.extend(
        [
            (f"rows_{yr}", rows),
            (f"missing_crash_date_{yr}", 0),
            (f"missing_share_crash_date_{yr}", "0.00000000"),
            (f"missing_number_of_persons_injured_{yr}", missing),
            (f"year_group_value_{yr}_row_count", rows),
        ]
    )
write_facts(OUT / "check_2.csv", facts2)

con.close()
