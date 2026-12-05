import csv
import datetime as dt
import duckdb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = str(ROOT / "data" / "crashes.parquet")
OUT = Path(__file__).resolve().parent

con = duckdb.connect()

def write_facts(option_id, facts):
    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

coverage = con.execute(f"""
    SELECT EXTRACT(year FROM crash_date)::INTEGER AS yr,
           COUNT(*)::BIGINT AS dated_rows,
           MIN(crash_date) AS first_date,
           MAX(crash_date) AS last_date
    FROM read_parquet('{DATA}')
    WHERE crash_date IS NOT NULL
    GROUP BY yr
    ORDER BY yr
""").fetchall()

full_years = []
year_facts = []
for yr, row_count, first_date, last_date in coverage:
    full = first_date == dt.date(yr, 1, 1) and last_date == dt.date(yr, 12, 31)
    if full:
        full_years.append(yr)
    year_facts.append((
        f"year_{yr}_coverage_and_dated_rows",
        f"{'full' if full else 'partial'}; {row_count} dated rows; first={first_date}; last={last_date}"
    ))

date_quality = con.execute(f"""
    SELECT COUNT(*) FILTER (WHERE crash_date IS NULL)::BIGINT AS missing_date,
           COUNT(*) FILTER (WHERE crash_date IN
               (DATE '0001-01-01', DATE '1900-01-01', DATE '1970-01-01', DATE '9999-12-31'))::BIGINT AS sentinel_date
    FROM read_parquet('{DATA}')
""").fetchone()

def year_clause():
    return ",".join(str(y) for y in full_years) if full_years else "NULL"

year_list = year_clause()

daily_by_year = con.execute(f"""
    SELECT EXTRACT(year FROM crash_date)::INTEGER AS yr, COUNT(*)::BIGINT AS n
    FROM read_parquet('{DATA}')
    WHERE crash_date IS NOT NULL AND EXTRACT(year FROM crash_date) IN ({year_list})
    GROUP BY yr ORDER BY yr
""").fetchall()
facts1 = [
    ("included_full_calendar_years", ", ".join(map(str, full_years)) if full_years else "none"),
    ("missing_crash_date_rows_in_source", str(date_quality[0])),
    ("crash_date_suspect_sentinel_rows_in_source", str(date_quality[1])),
    ("crash_date_type_limitation", "DATE type prevents empty-string, unknown-word, and impossible-date values; NULL checked separately"),
    ("plan_population_rows_in_included_years", str(sum(n for _, n in daily_by_year))),
]
facts1.extend(year_facts)
facts1.extend((f"plan_population_rows_year_{yr}", str(n)) for yr, n in daily_by_year)
write_facts(1, facts1)

outcome_missing = con.execute(f"""
    SELECT COUNT(*) FILTER (WHERE number_of_persons_injured IS NULL)::BIGINT AS injured_missing,
           COUNT(*) FILTER (WHERE number_of_persons_killed IS NULL)::BIGINT AS killed_missing,
           COUNT(*) FILTER (WHERE number_of_persons_injured IS NULL
                              OR number_of_persons_killed IS NULL)::BIGINT AS either_missing
    FROM read_parquet('{DATA}')
    WHERE crash_date IS NOT NULL AND EXTRACT(year FROM crash_date) IN ({year_list})
""").fetchone()

complete_by_year = con.execute(f"""
    SELECT EXTRACT(year FROM crash_date)::INTEGER AS yr, COUNT(*)::BIGINT AS n
    FROM read_parquet('{DATA}')
    WHERE crash_date IS NOT NULL AND EXTRACT(year FROM crash_date) IN ({year_list})
      AND number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
    GROUP BY yr ORDER BY yr
""").fetchall()

facts2 = [
    ("included_full_calendar_years", ", ".join(map(str, full_years)) if full_years else "none"),
    ("missing_crash_date_rows_in_source", str(date_quality[0])),
    ("crash_date_suspect_sentinel_rows_in_source", str(date_quality[1])),
    ("crash_date_type_limitation", "DATE type prevents empty-string, unknown-word, and impossible-date values; NULL checked separately"),
    ("number_of_persons_injured_missing_in_included_year_rows", str(outcome_missing[0])),
    ("number_of_persons_killed_missing_in_included_year_rows", str(outcome_missing[1])),
    ("rows_missing_either_overall_outcome_count_in_included_year_rows", str(outcome_missing[2])),
    ("outcome_column_value_check_limitation", "Only NULL missingness was checked; outcome values were not grouped or tallied"),
    ("complete_outcome_plan_population_rows_in_included_years", str(sum(n for _, n in complete_by_year))),
]
facts2.extend(year_facts)
facts2.extend((f"complete_outcome_plan_population_rows_year_{yr}", str(n)) for yr, n in complete_by_year)
write_facts(2, facts2)

print(f"Fully covered years: {full_years}")
print(f"Wrote {OUT / 'check_1.csv'} and {OUT / 'check_2.csv'}")
