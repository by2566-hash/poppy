import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
FACTOR_COLUMNS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN_VALUES = (
    "unknown",
    "unspecified",
    "not known",
    "not reported",
    "not stated",
    "n/a",
    "na",
    "none",
    "not applicable",
)
MALFORMED_VALUES = ("1", "80", "illnes")
FINAL_YEAR_START = 2013
FINAL_YEAR_END = 2025


def run_check(option_id: int) -> None:
    con = duckdb.connect()
    data_path = str(DATA).replace("'", "''")
    con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{data_path}')")
    bounds = con.execute(
        "SELECT min(crash_date), max(crash_date), count(*) FROM crashes"
    ).fetchone()
    min_date, max_date, total_rows = bounds
    years = con.execute(
        """
        SELECT year(crash_date) AS year, count(*) AS rows,
               min(crash_date) AS first_date, max(crash_date) AS last_date
        FROM crashes
        GROUP BY year(crash_date)
        ORDER BY year
        """
    ).fetchall()

    null_dates = con.execute(
        "SELECT count(*) FROM crashes WHERE crash_date IS NULL"
    ).fetchone()[0]
    scoped_rows = con.execute(
        "SELECT count(*) FROM crashes WHERE year(crash_date) BETWEEN ? AND ?",
        [FINAL_YEAR_START, FINAL_YEAR_END],
    ).fetchone()[0]
    facts = [
        ("population_rows_all_years", total_rows),
        (f"population_rows_years_{FINAL_YEAR_START}_{FINAL_YEAR_END}", scoped_rows),
    ]
    facts.extend(
        [
            ("crash_date_null_rows", null_dates),
            ("file_min_crash_date", min_date),
            ("file_max_crash_date", max_date),
            ("file_min_year", min_date.year),
            ("file_max_year", max_date.year),
        ]
    )
    for year, rows, first_date, last_date in years:
        year_label = "missing" if year is None else str(year)
        facts.extend(
            [
                (f"rows_year_{year_label}", rows),
                (f"first_date_year_{year_label}", first_date),
                (f"last_date_year_{year_label}", last_date),
            ]
        )
    for column in FACTOR_COLUMNS:
        quoted = '"' + column + '"'
        nulls, blanks, unknowns, malformed = con.execute(
            f"""
            SELECT
              count(*) FILTER (WHERE {quoted} IS NULL),
              count(*) FILTER (WHERE {quoted} IS NOT NULL AND trim({quoted}) = ''),
              count(*) FILTER (
                WHERE {quoted} IS NOT NULL
                  AND lower(trim({quoted})) IN ({','.join('?' for _ in UNKNOWN_VALUES)})
              ),
              count(*) FILTER (
                WHERE {quoted} IS NOT NULL
                  AND lower(trim({quoted})) IN ({','.join('?' for _ in MALFORMED_VALUES)})
              )
            FROM crashes
            WHERE year(crash_date) BETWEEN {FINAL_YEAR_START} AND {FINAL_YEAR_END}
            """,
            list(UNKNOWN_VALUES) + list(MALFORMED_VALUES),
        ).fetchone()
        facts.extend(
            [
                (f"{column}_null_rows", nulls),
                (f"{column}_blank_rows", blanks),
                (f"{column}_unknown_or_unspecified_rows", unknowns),
                (f"{column}_malformed_or_impossible_rows", malformed),
            ]
        )

    output = OUT / f"check_{option_id}.csv"
    with output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
    con.close()


if __name__ == "__main__":
    run_check(1)
    run_check(2)
