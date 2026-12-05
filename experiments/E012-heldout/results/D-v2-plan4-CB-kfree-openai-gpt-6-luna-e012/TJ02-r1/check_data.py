from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
OUTCOMES = [
    "number_of_persons_injured",
    "number_of_persons_killed",
]

con = duckdb.connect()
source = f"read_parquet('{DATA.as_posix()}')"
facts = []

total = con.execute(f"SELECT count(*) FROM {source}").fetchone()[0]
date_null = con.execute(
    f"SELECT count(*) FROM {source} WHERE crash_date IS NULL"
).fetchone()[0]
facts.extend(
    [
        ("source_rows_examined_for_date_filter", total),
        ("crash_date_missing_across_source_before_year_filter", date_null),
        (
            "crash_date_type_and_missing_encodings",
            "DATE; NULL is the only representable missing/unknown form in this typed column",
        ),
    ]
)

for year in range(2013, 2026):
    row_count, first_date, last_date = con.execute(
        f"""
        SELECT count(*), min(crash_date), max(crash_date)
        FROM {source}
        WHERE crash_date >= DATE '{year}-01-01'
          AND crash_date < DATE '{year + 1}-01-01'
        """
    ).fetchone()
    facts.append((f"rows_in_population_year_{year}", row_count))
    facts.append((f"observed_date_span_year_{year}", f"{first_date} through {last_date}"))

for column in OUTCOMES:
    missing = con.execute(
        f"""
        SELECT count(*)
        FROM {source}
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
          AND {column} IS NULL
        """
    ).fetchone()[0]
    facts.append((f"{column}_missing_in_population_years_2013_2025", missing))

for option_id in (1, 2):
    pd.DataFrame(facts, columns=["fact", "value"]).to_csv(
        OUT / f"check_{option_id}.csv", index=False
    )
