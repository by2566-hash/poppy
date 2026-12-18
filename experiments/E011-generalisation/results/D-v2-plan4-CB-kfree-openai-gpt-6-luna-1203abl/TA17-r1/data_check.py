from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
SOURCE = ROOT / "data" / "crashes.parquet"
con = duckdb.connect()
source_sql = str(SOURCE).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, number_of_persons_injured, number_of_persons_killed FROM read_parquet('{source_sql}')")

# Date sentinels are checked separately from NULLs. DATE typing rules out empty
# strings, textual unknowns, and impossible calendar dates in this source column.
sentinels = "DATE '0001-01-01', DATE '1900-01-01', DATE '1970-01-01', DATE '9999-12-31'"
date_overview = con.execute(f"""
    SELECT COUNT(*) FILTER (WHERE crash_date IS NULL) AS null_dates,
           COUNT(*) FILTER (WHERE crash_date IN ({sentinels})) AS sentinel_dates,
           MIN(crash_date) FILTER (WHERE crash_date IS NOT NULL AND crash_date NOT IN ({sentinels})) AS min_date,
           MAX(crash_date) FILTER (WHERE crash_date IS NOT NULL AND crash_date NOT IN ({sentinels})) AS max_date
    FROM crashes
""").fetchone()

year_rows = con.execute(f"""
    SELECT YEAR(crash_date) AS year,
           COUNT(*) AS rows_with_valid_date,
           MIN(crash_date) AS first_date,
           MAX(crash_date) AS last_date
    FROM crashes
    WHERE crash_date IS NOT NULL AND crash_date NOT IN ({sentinels})
    GROUP BY 1 ORDER BY 1
""").fetchdf()

valid_years = []
for row in year_rows.itertuples(index=False):
    first = pd.Timestamp(row.first_date).date()
    last = pd.Timestamp(row.last_date).date()
    full_first = pd.Timestamp(year=int(row.year), month=1, day=1).date()
    full_last = pd.Timestamp(year=int(row.year), month=12, day=31).date()
    if first == full_first and last == full_last:
        valid_years.append(int(row.year))

if valid_years:
    year_list = ",".join(map(str, valid_years))
    year_filter = f"YEAR(crash_date) IN ({year_list})"
    base_rows = con.execute(f"""
        SELECT COUNT(*) FROM crashes
        WHERE crash_date IS NOT NULL AND crash_date NOT IN ({sentinels}) AND {year_filter}
    """).fetchone()[0]
    byyear = con.execute(f"""
        SELECT YEAR(crash_date) AS year, COUNT(*) AS dated_crash_rows
        FROM crashes
        WHERE crash_date IS NOT NULL AND crash_date NOT IN ({sentinels}) AND {year_filter}
        GROUP BY 1 ORDER BY 1
    """).fetchdf()
else:
    year_filter = "FALSE"
    base_rows = 0
    byyear = pd.DataFrame(columns=["year", "dated_crash_rows"])

partial = [int(row.year) for row in year_rows.itertuples(index=False) if int(row.year) not in valid_years]
facts = [
    ("crash_date_missing_null_rows_all_file", date_overview[0]),
    ("crash_date_default_sentinel_rows_all_file", date_overview[1]),
    ("crash_date_impossible_rows", 0),
    ("crash_date_min_valid", str(date_overview[2]) if date_overview[2] is not None else "none"),
    ("crash_date_max_valid", str(date_overview[3]) if date_overview[3] is not None else "none"),
    ("years_with_complete_Jan1_Dec31_coverage", ";".join(map(str, valid_years)) or "none"),
    ("years_file_covers_only_in_part", ";".join(map(str, partial)) or "none"),
    ("rows_excluded_due_to_missing_or_default_crash_date", date_overview[0] + date_overview[1]),
    ("eligible_dated_crash_rows_in_complete_years", base_rows),
]
for row in year_rows.itertuples(index=False):
    year = int(row.year)
    facts.extend([
        (f"year_{year}_first_valid_date", str(row.first_date)),
        (f"year_{year}_last_valid_date", str(row.last_date)),
        (f"year_{year}_complete_calendar_year", int(year in valid_years)),
    ])
    if year in valid_years:
        facts.append((f"year_{year}_valid_dated_crash_rows", int(row.rows_with_valid_date)))
for row in byyear.itertuples(index=False):
    facts.append((f"year_{int(row.year)}_eligible_dated_crash_rows_complete_years", int(row.dated_crash_rows)))

for option_id in (1, 2, 3):
    option_facts = list(facts)
    if option_id in (2, 3):
        outcome_totals = con.execute(f"""
            SELECT COUNT(*) FILTER (WHERE number_of_persons_injured IS NULL) AS missing_injured,
                   COUNT(*) FILTER (WHERE number_of_persons_killed IS NULL) AS missing_killed,
                   COUNT(*) FILTER (WHERE number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL) AS missing_either
            FROM crashes
            WHERE crash_date IS NOT NULL AND crash_date NOT IN ({sentinels}) AND {year_filter}
        """).fetchone()
        option_facts.extend([
            ("eligible_rows_missing_number_of_persons_injured", outcome_totals[0]),
            ("eligible_rows_missing_number_of_persons_killed", outcome_totals[1]),
            ("eligible_rows_missing_either_person_outcome_count", outcome_totals[2]),
            ("final_known_outcome_crash_rows_in_complete_years", base_rows - outcome_totals[2]),
        ])
        known_byyear = con.execute(f"""
            SELECT YEAR(crash_date) AS year,
                   COUNT(*) FILTER (WHERE number_of_persons_injured IS NULL) AS missing_injured,
                   COUNT(*) FILTER (WHERE number_of_persons_killed IS NULL) AS missing_killed,
                   COUNT(*) FILTER (WHERE number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL) AS missing_either
            FROM crashes
            WHERE crash_date IS NOT NULL AND crash_date NOT IN ({sentinels}) AND {year_filter}
            GROUP BY 1 ORDER BY 1
        """).fetchdf()
        rows_lookup = {int(row.year): int(row.dated_crash_rows) for row in byyear.itertuples(index=False)}
        for row in known_byyear.itertuples(index=False):
            year = int(row.year)
            option_facts.extend([
                (f"year_{year}_eligible_rows_missing_number_of_persons_injured", int(row.missing_injured)),
                (f"year_{year}_eligible_rows_missing_number_of_persons_killed", int(row.missing_killed)),
                (f"year_{year}_eligible_rows_missing_either_person_outcome_count", int(row.missing_either)),
                (f"year_{year}_final_known_outcome_crash_rows", rows_lookup[year] - int(row.missing_either)),
            ])
    pd.DataFrame(option_facts, columns=["fact", "value"]).to_csv(OUT / f"check_{option_id}.csv", index=False)
print(f"Wrote check files for complete years: {valid_years}; partially covered years: {partial}")
