import csv
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)

con = duckdb.connect()
con.execute("SET TimeZone='UTC'")
facts = {}

# Dates identify the calendar years in both initial plans. Coverage uses only
# crash_date; annual population counts below apply each plan's date/time rules.
year_rows = con.execute("""
    SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
           COUNT(*) AS file_rows,
           MIN(crash_date) AS first_date,
           MAX(crash_date) AS last_date
    FROM read_parquet(?)
    WHERE crash_date IS NOT NULL
    GROUP BY year ORDER BY year
""", [str(DATA)]).fetchall()
all_years = [r[0] for r in year_rows]
coverage = {
    year: (first_date, last_date, file_count)
    for year, file_count, first_date, last_date in year_rows
}
years = [
    year for year, file_count, first_date, last_date in year_rows
    if str(first_date)[:10] == f"{year:04d}-01-01"
    and str(last_date)[:10] == f"{year:04d}-12-31"
]
facts["calendar years present (valid crash_date; candidate years)"] = ", ".join(map(str, all_years))
facts["final analysis years (complete calendar years only)"] = ", ".join(map(str, years))
facts["rows with missing crash_date (all file rows; cannot assign year)"] = con.execute(
    "SELECT COUNT(*) FROM read_parquet(?) WHERE crash_date IS NULL", [str(DATA)]
).fetchone()[0]

for year, file_count, first_date, last_date in year_rows:
    expected_start = f"{year:04d}-01-01"
    expected_end = f"{year:04d}-12-31"
    partial = str(first_date)[:10] > expected_start or str(last_date)[:10] < expected_end
    facts[f"year coverage {year} (rows with date; min..max; partial calendar year)"] = (
        f"{first_date}..{last_date}; {file_count} file rows; {'yes' if partial else 'no'}"
    )

if years:
    lo, hi = min(years), max(years)
    # Filter-column quality is checked before the relevant filter is applied.
    # Missing/default crash_time is therefore evaluated over dated rows in the
    # final analysis years, including weekends and non-rush-hour times.
    facts["crash_time rows missing (final analysis years, before weekday/rush filters)"] = con.execute("""
        SELECT COUNT(*) FROM read_parquet(?)
        WHERE crash_date IS NOT NULL
          AND EXTRACT(YEAR FROM crash_date) BETWEEN ? AND ?
          AND crash_time IS NULL
    """, [str(DATA), lo, hi]).fetchone()[0]
    facts["crash_time rows at 00:00:00 (final analysis years, before weekday/rush filters)"] = con.execute("""
        SELECT COUNT(*) FROM read_parquet(?)
        WHERE crash_date IS NOT NULL
          AND EXTRACT(YEAR FROM crash_date) BETWEEN ? AND ?
          AND crash_time = TIME '00:00:00'
    """, [str(DATA), lo, hi]).fetchone()[0]
    facts["crash_date rows at common sentinels 1900-01-01 or 1970-01-01 (final analysis years)"] = con.execute("""
        SELECT COUNT(*) FROM read_parquet(?)
        WHERE crash_date IN (DATE '1900-01-01', DATE '1970-01-01')
          AND EXTRACT(YEAR FROM crash_date) BETWEEN ? AND ?
    """, [str(DATA), lo, hi]).fetchone()[0]

    # The plan population is weekday rush-hour rows with nonmissing outcomes;
    # check the pre-outcome population too, so excluded incomplete outcomes
    # remain visible in the audit.
    base = """
        FROM read_parquet(?)
        WHERE crash_date IS NOT NULL
          AND EXTRACT(YEAR FROM crash_date) BETWEEN ? AND ?
          AND crash_time IS NOT NULL
          AND ISODOW(crash_date) BETWEEN 1 AND 5
          AND ((crash_time >= TIME '07:00:00' AND crash_time < TIME '10:00:00')
            OR (crash_time >= TIME '16:00:00' AND crash_time < TIME '19:00:00'))
    """
    args = [str(DATA), lo, hi]
    facts["qualifying weekday rush-hour rows before outcome completeness filter"] = con.execute(
        "SELECT COUNT(*) " + base, args
    ).fetchone()[0]
    facts["rows in planned population (complete injury and death fields)"] = con.execute(
        "SELECT COUNT(*) " + base + " AND number_of_persons_injured IS NOT NULL AND number_of_persons_killed IS NOT NULL", args
    ).fetchone()[0]
    facts["rush-hour rows missing number_of_persons_injured (population before outcome filter)"] = con.execute(
        "SELECT COUNT(*) " + base + " AND number_of_persons_injured IS NULL", args
    ).fetchone()[0]
    facts["rush-hour rows missing number_of_persons_killed (population before outcome filter)"] = con.execute(
        "SELECT COUNT(*) " + base + " AND number_of_persons_killed IS NULL", args
    ).fetchone()[0]
    facts["crash_date missing/invalid/impossible values"] = (
        "DATE type: NULL counted above; empty strings, unknown words, and impossible dates cannot be represented"
    )
    facts["crash_time invalid values"] = (
        "TIME type: NULL counted above; empty strings, unknown words, and impossible times cannot be represented"
    )

    for year in years:
        facts[f"planned population rows {year}"] = con.execute("""
            SELECT COUNT(*) FROM read_parquet(?)
            WHERE crash_date IS NOT NULL AND EXTRACT(YEAR FROM crash_date)=?
              AND crash_time IS NOT NULL AND ISODOW(crash_date) BETWEEN 1 AND 5
              AND ((crash_time >= TIME '07:00:00' AND crash_time < TIME '10:00:00')
                OR (crash_time >= TIME '16:00:00' AND crash_time < TIME '19:00:00'))
              AND number_of_persons_injured IS NOT NULL
              AND number_of_persons_killed IS NOT NULL
        """, [str(DATA), year]).fetchone()[0]
        facts[f"qualifying rush rows with incomplete outcomes {year}"] = con.execute("""
            SELECT COUNT(*) FROM read_parquet(?)
            WHERE crash_date IS NOT NULL AND EXTRACT(YEAR FROM crash_date)=?
              AND crash_time IS NOT NULL AND ISODOW(crash_date) BETWEEN 1 AND 5
              AND ((crash_time >= TIME '07:00:00' AND crash_time < TIME '10:00:00')
                OR (crash_time >= TIME '16:00:00' AND crash_time < TIME '19:00:00'))
              AND (number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL)
        """, [str(DATA), year]).fetchone()[0]

with (OUT / "check_1.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts.items())
with (OUT / "check_2.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts.items())
