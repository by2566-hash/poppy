import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
PARQUET = (ROOT / "data" / "crashes.parquet").as_posix()
OUT = Path(__file__).resolve().parent
START_YEAR = 2013
END_YEAR = 2025
UNKNOWN = [
    "",
    "unknown",
    "unspecified",
    "not stated",
    "not reported",
    "not applicable",
    "n/a",
    "na",
    "none",
    "-",
]
FACTOR_COLUMNS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]


def save_facts(path, facts):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows({"fact": key, "value": value} for key, value in facts)


def main():
    db = duckdb.connect()
    source = f"read_parquet('{PARQUET}')"
    in_period = (
        f"crash_date >= DATE '{START_YEAR}-01-01' "
        f"AND crash_date < DATE '{END_YEAR + 1}-01-01'"
    )

    # Date quality must include undated rows, which cannot pass a year filter.
    date_quality = db.execute(
        f"""SELECT
            count(*) FILTER (WHERE crash_date IS NULL) AS null_dates,
            count(*) FILTER (WHERE crash_date IN
                (DATE '0001-01-01', DATE '1900-01-01', DATE '1970-01-01')) AS sentinel_dates
        FROM {source}"""
    ).fetchone()

    annual = db.execute(
        f"""SELECT year(crash_date) AS yr, count(*) AS rows,
                   min(crash_date) AS first_date, max(crash_date) AS last_date
            FROM {source}
            WHERE {in_period}
            GROUP BY yr ORDER BY yr"""
    ).fetchall()
    annual_by_year = {row[0]: row for row in annual}
    expected_years = range(START_YEAR, END_YEAR + 1)

    facts_1 = [
        ("rows_in_source_with_null_crash_date_all_years", date_quality[0]),
        ("rows_in_source_with_sentinel_crash_date_all_years", date_quality[1]),
        ("crash_date_impossible_value_check", "DATE type cannot contain an invalid date string; checked sentinel dates are reported separately"),
        (
            f"rows_with_crash_date_in_{START_YEAR}_{END_YEAR}_inclusive",
            sum(row[1] for row in annual),
        ),
    ]
    for year in expected_years:
        row = annual_by_year.get(year)
        facts_1.append((f"rows_in_{year}", row[1] if row else 0))
        if row:
            first, last = row[2], row[3]
            expected_start = f"{year}-01-01"
            expected_end = f"{year}-12-31"
            partial = str(first) != expected_start or str(last) != expected_end
            facts_1.append((f"observed_date_bounds_{year}", f"{first} through {last}"))
            facts_1.append((f"year_{year}_observed_coverage_partial_by_bounds", str(partial).lower()))
        else:
            facts_1.append((f"year_{year}_observed_coverage", "no dated rows"))
    save_facts(OUT / "check_1.csv", facts_1)

    # The second framing checks only crash_date and the five planned factor fields.
    factor_facts = [
        ("rows_in_source_with_null_crash_date_all_years", date_quality[0]),
        ("rows_in_source_with_sentinel_crash_date_all_years", date_quality[1]),
        ("crash_date_impossible_value_check", "DATE type cannot contain an invalid date string; checked sentinel dates are reported separately"),
        ("factor_missing_tokens_checked", ", ".join(UNKNOWN)),
        (
            f"rows_with_crash_date_in_{START_YEAR}_{END_YEAR}_inclusive",
            sum(row[1] for row in annual),
        ),
    ]
    for year in expected_years:
        row = annual_by_year.get(year)
        factor_facts.append((f"population_rows_in_{year}", row[1] if row else 0))
        if row:
            first, last = row[2], row[3]
            partial = str(first) != f"{year}-01-01" or str(last) != f"{year}-12-31"
            factor_facts.append((f"observed_date_bounds_{year}", f"{first} through {last}"))
            factor_facts.append((f"year_{year}_observed_coverage_partial_by_bounds", str(partial).lower()))
        else:
            factor_facts.append((f"year_{year}_observed_coverage", "no dated rows"))

    for column in FACTOR_COLUMNS:
        normalized = f"lower(trim({column}))"
        missing_list = ", ".join("'" + value.replace("'", "''") + "'" for value in UNKNOWN)
        stats = db.execute(
            f"""SELECT
                count(*) FILTER (WHERE {column} IS NULL) AS nulls,
                count(*) FILTER (WHERE {column} IS NOT NULL AND {normalized} = '') AS empty_or_blank,
                count(*) FILTER (WHERE {column} IS NOT NULL AND {normalized} IN ({missing_list})) AS unknown_tokens
            FROM {source} WHERE {in_period}"""
        ).fetchone()
        missing_any = db.execute(
            f"""SELECT count(*) FROM {source}
                WHERE {in_period} AND
                ({column} IS NULL OR {normalized} IN ({missing_list}))"""
        ).fetchone()[0]
        factor_facts.extend(
            [
                (f"{column}_null_rows_in_years_before_factor_filter", stats[0]),
                (f"{column}_empty_or_blank_rows_in_years_before_factor_filter", stats[1]),
                (f"{column}_missing_any_form_rows_in_years_before_factor_filter", missing_any),
                (f"{column}_unknown_token_rows_in_years_before_factor_filter", stats[2]),
                (f"{column}_default_value_applicable", "no standard numeric/default code for this text field"),
                (f"{column}_impossible_value_audit", "cannot classify without an allowed-value codebook"),
            ]
        )
    save_facts(OUT / "check_2.csv", factor_facts)
    db.close()


if __name__ == "__main__":
    main()
