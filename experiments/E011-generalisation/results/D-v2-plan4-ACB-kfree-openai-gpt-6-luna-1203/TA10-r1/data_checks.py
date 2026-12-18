import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN_CODES = ("UNKNOWN", "UNSPECIFIED", "NOT PROVIDED", "NOT APPLICABLE", "N/A")


def add(facts, fact, value):
    facts.append((fact, str(value)))


def run_check(option_id, sum_injuries=False):
    selected = ["crash_date", *TYPE_COLUMNS]
    if sum_injuries:
        selected.append("number_of_persons_injured")
    con = duckdb.connect()
    con.execute("SET preserve_insertion_order = true")
    projection = ", ".join(f'"{name}"' for name in selected)
    con.execute(
        f"CREATE TEMP VIEW planned_rows AS SELECT {projection} "
        f"FROM read_parquet('{DATA.as_posix()}')"
    )
    types_present = " OR ".join(
        f"upper(trim(coalesce(\"{column}\", ''))) = 'MOTORCYCLE'"
        for column in TYPE_COLUMNS
    )
    facts = []

    # Plan population size and annual rows are counts only, not outcome totals.
    all_dates = con.execute(
        "SELECT count(*) AS rows, min(crash_date) AS first_date, "
        "max(crash_date) AS last_date, count(*) FILTER (WHERE crash_date IS NULL) AS missing_dates "
        "FROM planned_rows"
    ).fetchone()
    add(facts, "all_file_rows", all_dates[0])
    add(facts, "crash_date_missing_or_unassignable_rows", all_dates[3])
    add(facts, "first_observed_crash_date", all_dates[1])
    add(facts, "last_observed_crash_date", all_dates[2])
    if all_dates[1] is not None:
        add(facts, "first_year_coverage", f"{all_dates[1].year}: {all_dates[1]} through {all_dates[2] if all_dates[2].year == all_dates[1].year else 'December 31'}; partial at file boundary unless January 1 through December 31")
    if all_dates[2] is not None and all_dates[2].year != all_dates[1].year:
        add(facts, "last_year_coverage", f"{all_dates[2].year}: January 1 through {all_dates[2]}; partial at file boundary unless January 1 through December 31")

    annual = con.execute(
        f"SELECT year(crash_date) AS year, count(*) AS all_crash_rows, "
        f"count(*) FILTER (WHERE {types_present}) AS motorcycle_crash_rows "
        "FROM planned_rows WHERE crash_date IS NOT NULL "
        "GROUP BY year ORDER BY year"
    ).fetchall()
    for year, rows, motorcycle_rows in annual:
        add(facts, f"year_{year}_all_crash_rows", rows)
        add(facts, f"year_{year}_motorcycle_crash_rows", motorcycle_rows)

    # Filter-column quality is checked before applying the motorcycle filter.
    unknown_list = ", ".join("'" + item.replace("'", "''") + "'" for item in UNKNOWN_CODES)
    for column in TYPE_COLUMNS:
        col = f'"{column}"'
        stats = con.execute(
            f"SELECT count(*) FILTER (WHERE {col} IS NULL OR trim({col}) = '' "
            f"OR upper(trim({col})) IN ({unknown_list})) AS missing_or_unknown, "
            f"count(*) FILTER (WHERE {col} IS NULL) AS nulls, "
            f"count(*) FILTER (WHERE {col} IS NOT NULL AND trim({col}) = '') AS empty_strings, "
            f"count(*) FILTER (WHERE upper(trim(coalesce({col}, ''))) IN ({unknown_list})) AS unknown_tokens "
            "FROM planned_rows"
        ).fetchone()
        add(facts, f"{column}_missing_unknown_or_default_rows_before_motorcycle_filter", stats[0])
        add(facts, f"{column}_null_rows_before_motorcycle_filter", stats[1])
        add(facts, f"{column}_empty_string_rows_before_motorcycle_filter", stats[2])
        add(facts, f"{column}_unknown_token_rows_before_motorcycle_filter", stats[3])

    if sum_injuries:
        outcome = con.execute(
            f"SELECT count(*) FILTER (WHERE number_of_persons_injured IS NULL) AS missing "
            f"FROM planned_rows WHERE {types_present}"
        ).fetchone()[0]
        add(facts, "motorcycle_crash_rows_missing_number_of_persons_injured", outcome)
        for year, _, _ in annual:
            missing_year = con.execute(
                f"SELECT count(*) FROM planned_rows WHERE year(crash_date) = {int(year)} "
                f"AND ({types_present}) AND number_of_persons_injured IS NULL"
            ).fetchone()[0]
            add(facts, f"year_{year}_motorcycle_crash_rows_missing_number_of_persons_injured", missing_year)

    with (OUT / f"check_{option_id}.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
    con.close()


run_check(1, sum_injuries=False)
run_check(2, sum_injuries=True)
