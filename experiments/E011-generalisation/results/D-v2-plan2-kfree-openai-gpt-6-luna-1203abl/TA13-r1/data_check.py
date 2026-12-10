import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
ZIP_VALID = "coalesce(regexp_full_match(trim(CAST(zip_code AS VARCHAR)), '[0-9]{5}') AND trim(CAST(zip_code AS VARCHAR)) NOT IN ('00000', '99999'), FALSE)"
ZIP_MISSING = "zip_code IS NULL OR lower(trim(CAST(zip_code AS VARCHAR))) IN ('', 'unknown', 'unspecified', 'not known', 'n/a', 'na', 'null')"
OUTCOMES = [
    "number_of_persons_injured",
    "number_of_persons_killed",
]


def add(rows, fact, value):
    rows.append({"fact": fact, "value": value})


def main():
    con = duckdb.connect()
    for option_id in (1, 2):
        cols = ["crash_date", "zip_code"]
        if option_id == 2:
            cols += OUTCOMES
        select_cols = ", ".join(cols)
        parquet_path = str(DATA).replace("'", "''")
        con.execute(f"CREATE OR REPLACE TEMP VIEW check_rows AS SELECT {select_cols} FROM read_parquet('{parquet_path}')")
        outcome_complete = " AND ".join(f"{col} IS NOT NULL" for col in OUTCOMES)
        rows = []
        add(rows, "columns_read", ", ".join(cols))
        total, first_date, last_date = con.execute(
            "SELECT count(*), min(CAST(crash_date AS DATE)), max(CAST(crash_date AS DATE)) FROM check_rows"
        ).fetchone()
        add(rows, "population_rows_all_recorded_years", total)
        date_missing = con.execute("SELECT count(*) FROM check_rows WHERE crash_date IS NULL").fetchone()[0]
        add(rows, "crash_date_missing_rows", date_missing)
        add(rows, "first_crash_date", str(first_date))
        add(rows, "last_crash_date", str(last_date))
        year_stats = con.execute(
            "SELECT year(CAST(crash_date AS DATE)) AS y, count(*) AS n, min(CAST(crash_date AS DATE)) AS d0, max(CAST(crash_date AS DATE)) AS d1 FROM check_rows GROUP BY y ORDER BY y"
        ).fetchall()
        for year, n, d0, d1 in year_stats:
            add(rows, f"rows_in_year_{year}", n)
            partial = d0.strftime("%Y-%m-%d") != f"{year}-01-01" or d1.strftime("%Y-%m-%d") != f"{year}-12-31"
            add(rows, f"year_{year}_observed_date_span", f"{d0} to {d1}; calendar-boundary incomplete={str(partial).lower()}")

        missing_zip = con.execute(f"SELECT count(*) FROM check_rows WHERE {ZIP_MISSING}").fetchone()[0]
        default_zip = con.execute(
            "SELECT count(*) FROM check_rows WHERE trim(CAST(zip_code AS VARCHAR)) IN ('00000', '99999')"
        ).fetchone()[0]
        invalid_zip = con.execute(f"SELECT count(*) FROM check_rows WHERE NOT ({ZIP_VALID})").fetchone()[0]
        malformed_zip_nonmissing = con.execute(
            f"SELECT count(*) FROM check_rows WHERE zip_code IS NOT NULL AND NOT ({ZIP_VALID})"
        ).fetchone()[0]
        add(rows, "zip_code_missing_null_blank_or_unknown_word_rows", missing_zip)
        add(rows, "zip_code_default_placeholder_00000_or_99999_rows", default_zip)
        add(rows, "zip_code_not_a_usable_five_digit_code_rows", invalid_zip)
        add(rows, "non_null_zip_values_not_a_usable_five_digit_code_rows", malformed_zip_nonmissing)
        valid_zip_rows = total - invalid_zip
        add(rows, "usable_five_digit_zip_rows", valid_zip_rows)
        add(rows, "zip_missing_or_invalid_share_of_all_rows", round(invalid_zip / total, 6))

        if option_id == 2:
            for col in OUTCOMES:
                n_missing = con.execute(f"SELECT count(*) FROM check_rows WHERE {col} IS NULL").fetchone()[0]
                add(rows, f"{col}_missing_rows", n_missing)
            incomplete = con.execute(f"SELECT count(*) FROM check_rows WHERE NOT ({outcome_complete})").fetchone()[0]
            add(rows, "rows_missing_at_least_one_of_total_injury_or_fatality_counts", incomplete)
            add(rows, "rows_complete_for_total_injury_and_fatality_counts", total - incomplete)
            add(rows, "share_missing_at_least_one_total_outcome_count", round(incomplete / total, 6))
            by_year = con.execute(
                f"SELECT year(CAST(crash_date AS DATE)), count(*), count(*) FILTER (WHERE NOT ({outcome_complete})) FROM check_rows GROUP BY 1 ORDER BY 1"
            ).fetchall()
            for year, year_total, n in by_year:
                add(rows, f"year_{year}_rows_missing_at_least_one_person_outcome_count", n)
                add(rows, f"year_{year}_metric_complete_rows", year_total - n)
                add(rows, f"year_{year}_missing_outcome_share", round(n / year_total, 6))

        path = OUT / f"check_{option_id}.csv"
        with path.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["fact", "value"])
            writer.writeheader()
            writer.writerows(rows)
        con.execute("DROP VIEW check_rows")
    con.close()


if __name__ == "__main__":
    main()
