from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
PARQUET = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
FIRST_YEAR = 2013
LAST_YEAR = 2025

con = duckdb.connect()
source = f"read_parquet('{PARQUET.as_posix()}')"
date_nulls = con.execute(
    f"SELECT count(*) FROM {source} WHERE crash_date IS NULL"
).fetchone()[0]
years = con.execute(
    f"""
    SELECT year(crash_date) AS year,
           count(*) AS dated_rows,
           count(*) FILTER (WHERE number_of_persons_killed IS NULL) AS missing_death_rows,
           count(*) FILTER (WHERE number_of_persons_killed IS NOT NULL) AS included_rows,
           min(crash_date) AS first_date,
           max(crash_date) AS last_date
    FROM {source}
    WHERE crash_date >= DATE '{FIRST_YEAR}-01-01'
      AND crash_date < DATE '{LAST_YEAR + 1}-01-01'
    GROUP BY year
    ORDER BY year
    """
).df()
total_dated = int(years["dated_rows"].sum()) if not years.empty else 0
total_missing_deaths = int(years["missing_death_rows"].sum()) if not years.empty else 0
total_included = int(years["included_rows"].sum()) if not years.empty else 0

for option_id in (1, 2):
    facts = [
        {"fact": "rows with missing crash_date in file (cannot assign to year)", "value": int(date_nulls)},
        {"fact": f"rows dated {FIRST_YEAR}-{LAST_YEAR} inclusive before outcome-missing exclusion", "value": total_dated},
        {"fact": "rows in final population after excluding missing number_of_persons_killed", "value": total_included},
        {"fact": "rows in date range with missing number_of_persons_killed", "value": total_missing_deaths},
    ]
    for row in years.itertuples(index=False):
        year = int(row.year)
        facts.extend([
            {"fact": f"{year}: date-range rows before outcome-missing exclusion", "value": int(row.dated_rows)},
            {"fact": f"{year}: final-population rows after outcome-missing exclusion", "value": int(row.included_rows)},
            {"fact": f"{year}: rows with missing number_of_persons_killed", "value": int(row.missing_death_rows)},
            {"fact": f"{year}: observed date coverage (first to last crash_date)", "value": f"{row.first_date} to {row.last_date}"},
        ])
        expected_start = pd.Timestamp(year=year, month=1, day=1)
        expected_end = pd.Timestamp(year=year, month=12, day=31)
        partial = pd.Timestamp(row.first_date) != expected_start or pd.Timestamp(row.last_date) != expected_end
        facts.append({"fact": f"{year}: observed date coverage is partial by calendar endpoints", "value": bool(partial)})
    pd.DataFrame(facts).to_csv(OUT / f"check_{option_id}.csv", index=False)
