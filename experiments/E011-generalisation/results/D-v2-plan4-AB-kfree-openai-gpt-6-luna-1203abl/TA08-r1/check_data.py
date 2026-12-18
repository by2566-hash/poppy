import csv
import datetime as dt
from pathlib import Path

import duckdb


DATA = Path("data/crashes.parquet")
OUT = Path("out")
OUT.mkdir(exist_ok=True)

con = duckdb.connect()
data_path = DATA.as_posix().replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, number_of_persons_injured, number_of_persons_killed FROM read_parquet('{data_path}')")

# Date-only coverage scan: it establishes candidate complete years before any
# analysis outcomes are queried.
date_rows = con.execute(
    """
    SELECT crash_date, COUNT(*) AS row_count
    FROM crashes
    WHERE crash_date IS NOT NULL
    GROUP BY crash_date
    ORDER BY crash_date
    """
).fetchall()
date_min = date_rows[0][0] if date_rows else None
date_max = date_rows[-1][0] if date_rows else None
years = sorted({date.year for date, _ in date_rows})
complete_years = [
    year for year in years
    if date_min <= dt.date(year, 1, 1) and date_max >= dt.date(year, 12, 31)
]
yearly_rows = {year: sum(count for date, count in date_rows if date.year == year) for year in years}

all_date_facts = {
    "date.nonnull.min": str(date_min) if date_min else "none",
    "date.nonnull.max": str(date_max) if date_max else "none",
    "date.null.rows": con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0],
    "date.impossible_before_1900.rows": con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date < DATE '1900-01-01'").fetchone()[0],
    "date.impossible_after_today.rows": con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date > CURRENT_DATE").fetchone()[0],
    "date.default_1900_01_01.rows": con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date = DATE '1900-01-01'").fetchone()[0],
    "date.default_1970_01_01.rows": con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date = DATE '1970-01-01'").fetchone()[0],
    "date.default_2000_01_01.rows": con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date = DATE '2000-01-01'").fetchone()[0],
}

date_grouped_rows = con.execute(
    """
    SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year, COUNT(*) AS row_count,
           MIN(crash_date) AS first_date, MAX(crash_date) AS last_date,
           COUNT(*) FILTER (WHERE EXTRACT(MONTH FROM crash_date) NOT BETWEEN 1 AND 12) AS impossible_month_rows,
           COUNT(*) FILTER (WHERE crash_date IN (DATE '1900-01-01', DATE '1970-01-01', DATE '2000-01-01')) AS default_date_rows
    FROM crashes
    WHERE crash_date IS NOT NULL
    GROUP BY year
    ORDER BY year
    """
).fetchall()

rows = []
def add(fact, value):
    rows.append((fact, str(value)))

for plan_id in (1, 2):
    add(f"plan_{plan_id}.candidate_years", ",".join(map(str, years)) if years else "none")
    add(f"plan_{plan_id}.complete_years", ",".join(map(str, complete_years)) if complete_years else "none")
    add(f"plan_{plan_id}.partial_years", ",".join(str(y) for y in years if y not in complete_years) if years else "none")
    for key, value in all_date_facts.items():
        add(f"plan_{plan_id}.{key}", value)
    add(f"plan_{plan_id}.rows.all_file", con.execute("SELECT COUNT(*) FROM crashes").fetchone()[0])
    add(f"plan_{plan_id}.rows.missing_or_unusable_date", all_date_facts["date.null.rows"] + all_date_facts["date.impossible_before_1900.rows"] + all_date_facts["date.impossible_after_today.rows"])
    add(f"plan_{plan_id}.rows.used_dates_complete_years", sum(yearly_rows.get(y, 0) for y in complete_years))
    for year, count in yearly_rows.items():
        add(f"plan_{plan_id}.year_{year}.rows_with_usable_date", count)
    for year, count, first_date, last_date, impossible_months, default_dates in date_grouped_rows:
        if year in complete_years:
            add(f"plan_{plan_id}.year_{year}.date_first", first_date)
            add(f"plan_{plan_id}.year_{year}.date_last", last_date)
            add(f"plan_{plan_id}.year_{year}.group_month_impossible_rows", impossible_months)
            add(f"plan_{plan_id}.year_{year}.group_date_default_rows", default_dates)

    if plan_id == 2:
        eligible = ",".join(map(str, complete_years))
        if eligible:
            add(
                "plan_2.outcome_any_missing_rows_in_used_years",
                con.execute(
                    f"SELECT COUNT(*) FROM crashes WHERE crash_date IS NOT NULL AND EXTRACT(YEAR FROM crash_date) IN ({eligible}) AND (number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL)"
                ).fetchone()[0],
            )
            for column in ("number_of_persons_injured", "number_of_persons_killed"):
                missing = con.execute(
                    f"SELECT COUNT(*) FROM crashes WHERE crash_date IS NOT NULL AND EXTRACT(YEAR FROM crash_date) IN ({eligible}) AND {column} IS NULL"
                ).fetchone()[0]
                add(f"plan_2.outcome_{column}.missing_rows_in_used_years", missing)
                for year in complete_years:
                    count = con.execute(
                        f"SELECT COUNT(*) FROM crashes WHERE crash_date IS NOT NULL AND EXTRACT(YEAR FROM crash_date) = {year} AND {column} IS NULL"
                    ).fetchone()[0]
                    add(f"plan_2.year_{year}.outcome_{column}.missing_rows", count)
            for year in complete_years:
                count = con.execute(
                    f"SELECT COUNT(*) FROM crashes WHERE crash_date IS NOT NULL AND EXTRACT(YEAR FROM crash_date) = {year} AND (number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL)"
                ).fetchone()[0]
                add(f"plan_2.year_{year}.outcome_any_missing_rows", count)
        else:
            add("plan_2.outcome_any_missing_rows_in_used_years", 0)
            add("plan_2.outcome_number_of_persons_injured.missing_rows_in_used_years", 0)
            add("plan_2.outcome_number_of_persons_killed.missing_rows_in_used_years", 0)

for plan_id in (1, 2):
    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(row for row in rows if row[0].startswith(f"plan_{plan_id}."))

print("Observed date years:", years)
print("Complete endpoint-covered years:", complete_years)
print("Year row counts:", yearly_rows)
