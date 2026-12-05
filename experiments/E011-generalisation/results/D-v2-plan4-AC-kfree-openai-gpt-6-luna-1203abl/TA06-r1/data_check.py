import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
PARQUET = ROOT / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent
TARGET = ("BRONX", "MANHATTAN")
VALID_BOROUGHS = {"BRONX", "MANHATTAN", "BROOKLYN", "QUEENS", "STATEN ISLAND"}
UNKNOWN = {"", "UNKNOWN", "UNSPECIFIED", "N/A", "NA", "NONE", "NULL", "NOT KNOWN", "0", "UNREPORTED"}
OUTCOME_COLUMNS = {
    1: ("number_of_motorist_injured", "number_of_motorist_killed"),
    2: ("number_of_motorist_killed",),
    3: ("number_of_motorist_injured", "number_of_motorist_killed"),
}


def scalar(con, query, params=()):
    return con.execute(query, params).fetchone()[0]


def main():
    con = duckdb.connect()
    source = str(PARQUET).replace("'", "''")
    con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{source}')")
    years = [r[0] for r in con.execute("SELECT DISTINCT year(crash_date) FROM crashes WHERE crash_date IS NOT NULL ORDER BY 1").fetchall()]
    rows = []
    outcome_rows = {1: [], 2: [], 3: []}

    def add(fact, value):
        rows.append({"fact": fact, "value": value})

    add("plan_years", ", ".join(map(str, years)) if years else "none")
    add("target_borough_crash_rows_in_all_planned_years_before_outcome_filter", scalar(
        con,
        "SELECT count(*) FROM crashes WHERE year(crash_date) IS NOT NULL AND upper(trim(coalesce(borough, ''))) IN (?, ?)",
        TARGET,
    ))
    add("crash_date_missing_or_unusable_in_target_borough_rows", scalar(
        con,
        "SELECT count(*) FROM crashes WHERE upper(trim(coalesce(borough, ''))) IN (?, ?) AND crash_date IS NULL",
        TARGET,
    ))
    date_extrema = con.execute("SELECT min(crash_date), max(crash_date) FROM crashes WHERE crash_date IS NOT NULL").fetchone()
    add("file_first_crash_date", str(date_extrema[0]))
    add("file_last_crash_date", str(date_extrema[1]))
    partial_years = []
    for year in years:
        low, high = con.execute(
            "SELECT min(crash_date), max(crash_date) FROM crashes WHERE year(crash_date) = ?", [year]
        ).fetchone()
        partial = str(low) != f"{year}-01-01" or str(high) != f"{year}-12-31"
        if partial:
            partial_years.append(year)
        add(f"year_{year}_date_coverage", f"{low} through {high}; {'partial by observed date bounds' if partial else 'full calendar-year bounds'}")
        count = scalar(
            con,
            "SELECT count(*) FROM crashes WHERE year(crash_date) = ? AND upper(trim(coalesce(borough, ''))) IN (?, ?)",
            [year, *TARGET],
        )
        add(f"year_{year}_target_borough_crash_rows_before_outcome_filter", count)
        for borough in TARGET:
            borough_count = scalar(
                con,
                "SELECT count(*) FROM crashes WHERE year(crash_date) = ? AND upper(trim(coalesce(borough, ''))) = ?",
                [year, borough],
            )
            add(f"year_{year}_{borough.lower()}_population_rows_grouped_by_borough", borough_count)

    # Borough is checked before its filter on all rows in the planned date years.
    year_expr = "year(crash_date) IS NOT NULL" if years else "FALSE"
    year_rows = f"FROM crashes WHERE {year_expr}"
    add("borough_missing_null_in_planned_year_rows", scalar(con, f"SELECT count(*) {year_rows} AND borough IS NULL"))
    add("borough_missing_empty_or_unknown_nonnull_in_planned_year_rows", scalar(
        con,
        f"SELECT count(*) {year_rows} AND borough IS NOT NULL AND upper(trim(borough)) IN ({','.join('?' for _ in UNKNOWN)})",
        tuple(UNKNOWN),
    ))
    add("borough_impossible_value_in_planned_year_rows", scalar(
        con,
        f"SELECT count(*) {year_rows} AND borough IS NOT NULL AND upper(trim(borough)) <> '' AND upper(trim(borough)) NOT IN ({','.join('?' for _ in VALID_BOROUGHS | UNKNOWN)})",
        tuple(VALID_BOROUGHS | UNKNOWN),
    ))
    add("borough_default_value_in_planned_year_rows", scalar(
        con,
        f"SELECT count(*) {year_rows} AND upper(trim(coalesce(borough, ''))) = '0'",
    ))

    for framing, cols in OUTCOME_COLUMNS.items():
        for borough in TARGET:
            for year in years:
                for col in cols:
                    count = scalar(
                        con,
                        f"SELECT count(*) FROM crashes WHERE year(crash_date) = ? AND upper(trim(coalesce(borough, ''))) = ? AND {col} IS NULL",
                        [year, borough],
                    )
                    outcome_rows[framing].append({"fact": f"framing_{framing}_{borough.lower()}_{year}_{col}_missing_rows", "value": count})
            for col in cols:
                count = scalar(
                    con,
                    f"SELECT count(*) FROM crashes WHERE year(crash_date) IS NOT NULL AND upper(trim(coalesce(borough, ''))) = ? AND {col} IS NULL",
                    [borough],
                )
                outcome_rows[framing].append({"fact": f"framing_{framing}_{borough.lower()}_all_planned_years_{col}_missing_rows", "value": count})

    add("partial_years_by_observed_date_bounds", ", ".join(map(str, partial_years)) if partial_years else "none")
    complete_years = [year for year in years if year not in partial_years]
    if complete_years:
        placeholders = ",".join("?" for _ in complete_years)
        add("complete_calendar_years_retained_for_final_plans", ", ".join(map(str, complete_years)))
        add("target_borough_crash_rows_in_complete_years_before_outcome_filter", scalar(
            con,
            f"SELECT count(*) FROM crashes WHERE year(crash_date) IN ({placeholders}) AND upper(trim(coalesce(borough, ''))) IN (?, ?)",
            [*complete_years, *TARGET],
        ))
        add("borough_missing_null_in_complete_year_rows_before_borough_filter", scalar(
            con,
            f"SELECT count(*) FROM crashes WHERE year(crash_date) IN ({placeholders}) AND borough IS NULL",
            complete_years,
        ))
        add("borough_empty_or_unknown_nonnull_in_complete_year_rows_before_borough_filter", scalar(
            con,
            f"SELECT count(*) FROM crashes WHERE year(crash_date) IN ({placeholders}) AND borough IS NOT NULL AND upper(trim(borough)) IN ({','.join('?' for _ in UNKNOWN)})",
            [*complete_years, *UNKNOWN],
        ))
        for borough in TARGET:
            add(f"{borough.lower()}_crash_rows_in_complete_years_before_outcome_filter", scalar(
                con,
                f"SELECT count(*) FROM crashes WHERE year(crash_date) IN ({placeholders}) AND upper(trim(coalesce(borough, ''))) = ?",
                [*complete_years, borough],
            ))
    for framing in (1, 2, 3):
        path = OUT / f"check_{framing}.csv"
        with path.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=("fact", "value"))
            writer.writeheader()
            writer.writerows(rows + outcome_rows[framing])
    print(json.dumps({"years": years, "partial_years": partial_years, "date_extrema": list(map(str, date_extrema)), "checks": len(rows)}, indent=2))


if __name__ == "__main__":
    main()
