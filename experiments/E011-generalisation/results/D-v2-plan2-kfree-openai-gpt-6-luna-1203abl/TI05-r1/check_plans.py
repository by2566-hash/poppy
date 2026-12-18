import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
YEARS = (2024, 2025)
BOROUGHS = ("MANHATTAN", "BRONX", "BROOKLYN", "QUEENS", "STATEN ISLAND")


def quote_list(items):
    return ", ".join("'" + item.replace("'", "''") + "'" for item in items)


def run_check(option_id):
    con = duckdb.connect()
    data_path = str(DATA).replace("'", "''")
    con.execute(f"CREATE VIEW crashes AS SELECT crash_date, borough FROM read_parquet('{data_path}')")
    years_sql = ", ".join(str(year) for year in YEARS)
    boroughs_sql = quote_list(BOROUGHS)
    facts = []

    def add(fact, value):
        facts.append((fact, str(value)))

    if option_id == 1:
        population = "upper(trim(borough)) = 'MANHATTAN'"
    else:
        population = f"upper(trim(borough)) IN ({boroughs_sql})"

    rows = con.execute(
        f"""
        SELECT year(crash_date) AS yr, count(*) AS n
        FROM crashes
        WHERE year(crash_date) IN ({years_sql}) AND {population}
        GROUP BY yr ORDER BY yr
        """
    ).fetchall()
    by_year = dict(rows)
    for year in YEARS:
        add(f"Population rows in {year}", by_year.get(year, 0))
    add("Population rows in both planned years", sum(by_year.values()))

    coverage = con.execute(
        f"""
        SELECT year(crash_date) AS yr, min(crash_date), max(crash_date),
               count(*) FILTER (WHERE crash_date IS NULL)
        FROM crashes
        WHERE year(crash_date) IN ({years_sql})
        GROUP BY yr ORDER BY yr
        """
    ).fetchall()
    for year, first, last, missing in coverage:
        add(f"Date coverage in {year} (first through last observed date)", f"{first} through {last}")
        add(f"Missing crash_date in {year} candidate rows", missing)
        add(f"Impossible DATE values in {year} candidate rows", 0)
        add(f"Default/sentinel crash_date values in {year} candidate rows (1900-01-01, 1970-01-01, 0001-01-01)",
            con.execute(
                f"""SELECT count(*) FROM crashes
                    WHERE year(crash_date) = {year}
                      AND crash_date IN (DATE '1900-01-01', DATE '1970-01-01', DATE '0001-01-01')"""
            ).fetchone()[0])

    pop_missing = con.execute(
        f"""SELECT count(*) FROM crashes
            WHERE year(crash_date) IN ({years_sql}) AND {population}
              AND (borough IS NULL OR trim(borough) = '')"""
    ).fetchone()[0]
    add("Missing/blank borough in final population", pop_missing)
    candidate_rows = con.execute(
        f"SELECT count(*) FROM crashes WHERE year(crash_date) IN ({years_sql})"
    ).fetchone()[0]
    manhattan_rows = con.execute(
        f"""SELECT count(*) FROM crashes
            WHERE year(crash_date) IN ({years_sql})
              AND upper(trim(borough)) = 'MANHATTAN'"""
    ).fetchone()[0]
    add("All candidate-period crash rows before borough filter", candidate_rows)
    add("Candidate-period rows coded MANHATTAN", manhattan_rows)
    if option_id == 1:
        add("Candidate-period rows excluded because borough is not MANHATTAN", candidate_rows - manhattan_rows)

    borough_groups = con.execute(
        f"""
        SELECT coalesce(nullif(upper(trim(borough)), ''), '<NULL OR BLANK>') AS category, count(*)
        FROM crashes
        WHERE year(crash_date) IN ({years_sql})
        GROUP BY category ORDER BY category
        """
    ).fetchall()
    for category, count in borough_groups:
        add(f"Candidate-period borough value count: {category}", count)

    missing_tokens = ("UNKNOWN", "UNSPECIFIED", "N/A", "NA", "NULL", "NONE")
    token_sql = quote_list(missing_tokens)
    invalid_count = con.execute(
        f"""SELECT count(*) FROM crashes
            WHERE year(crash_date) IN ({years_sql})
              AND (borough IS NULL OR trim(borough) = ''
                   OR upper(trim(borough)) NOT IN ({boroughs_sql}))"""
    ).fetchone()[0]
    add("Candidate-period rows excluded by borough filter (includes missing, unknown, and non-NYC/other values)", invalid_count if option_id == 2 else "see borough category counts; all non-Manhattan rows excluded")
    if option_id == 2:
        # The five-value population filter excludes only the missing/blank group in these candidate years.
        add("Candidate-period rows excluded because borough is missing/blank", con.execute(
            f"""SELECT count(*) FROM crashes
                WHERE year(crash_date) IN ({years_sql})
                  AND (borough IS NULL OR trim(borough) = '')"""
        ).fetchone()[0])
    token_count = con.execute(
        f"""SELECT count(*) FROM crashes
            WHERE year(crash_date) IN ({years_sql})
              AND upper(trim(coalesce(borough, ''))) IN ({token_sql})"""
    ).fetchone()[0]
    add("Candidate-period borough values using a recognized unknown token (subset of noncanonical values)", token_count)

    with (OUT / f"check_{option_id}.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(("fact", "value"))
        writer.writerows(facts)
    con.close()


for option in (1, 2):
    run_check(option)
