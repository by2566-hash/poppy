import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
MISSING_WORDS = {"unknown", "unspecified", "not known", "not reported", "n/a", "na", "none"}


def qident(name):
    return '"' + name.replace('"', '""') + '"'


def main():
    con = duckdb.connect()
    escaped_data = str(DATA).replace("'", "''")
    con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{escaped_data}')")
    cols = ["crash_date", *FACTORS]
    cols_sql = ", ".join(qident(c) for c in cols)
    total = con.execute("SELECT count(*) FROM crashes").fetchone()[0]
    all_date_null = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
    year_rows = con.execute(
        "SELECT year(crash_date) AS yr, count(*) AS n, min(crash_date), max(crash_date) "
        "FROM crashes WHERE crash_date IS NOT NULL GROUP BY yr ORDER BY yr"
    ).fetchall()
    represented_years = [r[0] for r in year_rows]
    # Following the initial all-years plan, exclude the two partial edge years
    # from the final comparison population after the coverage check.
    years = [yr for yr in represented_years if yr not in (min(represented_years), max(represented_years))]
    facts = []

    def add(k, v):
        facts.append((str(k), str(v)))

    add("all_file_crash_rows", total)
    add("crash_date_missing_or_null_all_file_rows", all_date_null)
    add("calendar_years_with_valid_crash_date", ", ".join(map(str, represented_years)))
    add("final_plan_full_calendar_years", ", ".join(map(str, years)))
    for yr, n, dmin, dmax in year_rows:
        add(f"plan_year_{yr}_valid_date_rows", n)
        add(f"plan_year_{yr}_observed_date_range", f"{dmin} through {dmax}")
        partial = []
        if dmin.month != 1 or dmin.day != 1:
            partial.append("first observed date is after January 1")
        if dmax.month != 12 or dmax.day != 31:
            partial.append("last observed date is before December 31")
        add(f"plan_year_{yr}_coverage", "partial: " + "; ".join(partial) if partial else "full calendar-year date range represented")

    # Check factor-column quality on the final-plan full calendar years,
    # before applying the road-rage proxy condition.
    for col in FACTORS:
        q = qident(col)
        nulls, blanks, unknown, known_default = con.execute(
            f"SELECT "
            f"count(*) FILTER (WHERE {q} IS NULL), "
            f"count(*) FILTER (WHERE {q} IS NOT NULL AND trim(CAST({q} AS VARCHAR)) = ''), "
            f"count(*) FILTER (WHERE {q} IS NOT NULL AND lower(trim(CAST({q} AS VARCHAR))) IN (" + ",".join("?" for _ in MISSING_WORDS) + ")), "
            f"count(*) FILTER (WHERE {q} IS NOT NULL AND lower(trim(CAST({q} AS VARCHAR))) = 'unspecified') "
            f"FROM crashes WHERE crash_date IS NOT NULL AND year(crash_date) IN ({','.join('?' for _ in years)})",
            [*sorted(MISSING_WORDS), *years],
        ).fetchone()
        missing_any = con.execute(
            f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND year(crash_date) IN ({','.join('?' for _ in years)}) "
            f"AND ({q} IS NULL OR trim(CAST({q} AS VARCHAR)) = '' OR lower(trim(CAST({q} AS VARCHAR))) IN ({','.join('?' for _ in MISSING_WORDS)}))",
            [*years, *sorted(MISSING_WORDS)],
        ).fetchone()[0]
        add(f"{col}_null_rows", nulls)
        add(f"{col}_blank_rows", blanks)
        add(f"{col}_unknown_word_rows", unknown)
        add(f"{col}_missing_any_form_rows", missing_any)
        add(f"{col}_default_unspecified_rows", known_default)
        numeric_looking = con.execute(
            f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL "
            f"AND year(crash_date) IN ({','.join('?' for _ in years)}) "
            f"AND regexp_full_match(trim(CAST({q} AS VARCHAR)), '[0-9]+')",
            years,
        ).fetchone()[0]
        add(f"{col}_numeric_looking_impossible_category_rows", numeric_looking)

    # Row-population and denominator checks only; do not calculate the outcome here.
    for yr in years:
        all_n = con.execute(
            "SELECT count(*) FROM crashes "
            "WHERE crash_date IS NOT NULL AND year(crash_date) = ?",
            [yr],
        ).fetchone()[0]
        add(f"plan_population_year_{yr}_all_valid_date_rows", all_n)
    final_total_rows = sum(n for yr, n, _, _ in year_rows if yr in years)
    add("final_plan_total_rows_2013_2025", final_total_rows)
    add("excluded_partial_first_year_rows_2012", year_rows[0][1])
    add("excluded_partial_last_year_rows_2026", year_rows[-1][1])
    annual_counts = [(yr, n) for yr, n, _, _ in year_rows if yr in years]
    changes = [(abs(b[1] - a[1]), a[0], b[0], b[1] - a[1]) for a, b in zip(annual_counts, annual_counts[1:])]
    largest = max(changes)
    add("largest_absolute_adjacent_year_change_in_final_plan_rows", f"{largest[1]} to {largest[2]}: {largest[3]:+d} rows (absolute {largest[0]})")
    with (OUT / "check_1.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["fact", "value"])
        w.writerows(facts)
    with (OUT / "check_2.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["fact", "value"])
        w.writerows(facts)
    print(f"Checked {total} rows; valid-date years: {years}; wrote check_1.csv and check_2.csv")


if __name__ == "__main__":
    main()
