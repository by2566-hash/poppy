from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = "('', 'unspecified', 'unknown', 'not reported', 'not applicable', 'n/a')"


def factor_unknown(col):
    return f"({col} IS NULL OR lower(trim({col})) IN {UNKNOWN})"


conn = duckdb.connect()
parquet = str(ROOT / "data" / "crashes.parquet")
conn.execute("CREATE VIEW crashes AS SELECT crash_date, " + ", ".join(FACTORS) + f" FROM read_parquet('{parquet}')")

# The coverage check uses only crash_date, to distinguish incomplete file years from
# years that happen to have fewer members of a filtered denominator.
coverage = conn.execute(
    """SELECT year(crash_date) AS yr, min(crash_date) AS first_date,
              max(crash_date) AS last_date, count(*) AS dated_rows
       FROM crashes WHERE crash_date IS NOT NULL GROUP BY yr ORDER BY yr"""
).fetchdf()

for option_id in (1, 2, 3):
    conditions = ["crash_date IS NOT NULL"]
    if option_id == 3:
        known = " OR ".join(f"NOT {factor_unknown(col)}" for col in FACTORS)
        conditions.append(f"({known})")
    population = " AND ".join(conditions)

    by_year = conn.execute(
        f"""SELECT year(crash_date) AS yr, count(*) AS population_rows
            FROM crashes WHERE {population} GROUP BY yr ORDER BY yr"""
    ).fetchdf()

    pop_rows = int(by_year["population_rows"].sum()) if not by_year.empty else 0
    facts = [("population_rows_with_usable_crash_date" if option_id != 3 else
              "population_rows_with_usable_crash_date_and_at_least_one_specified_factor", pop_rows)]
    facts.extend([
        ("crash_date_null_rows_in_population", 0),
        ("crash_date_impossible_date_values", "not representable in the DATE-typed column"),
        ("contributing_factor_impossible_category_values", "not assessable: no allowed-category dictionary was supplied"),
    ])
    for row in by_year.itertuples(index=False):
        facts.append((f"population_rows_year_{int(row.yr)}", int(row.population_rows)))

    for row in coverage.itertuples(index=False):
        year = int(row.yr)
        first = pd.Timestamp(row.first_date)
        last = pd.Timestamp(row.last_date)
        full_start = pd.Timestamp(year=year, month=1, day=1)
        full_end = pd.Timestamp(year=year, month=12, day=31)
        partial = first > full_start or last < full_end
        facts.extend([
            (f"file_year_{year}_first_crash_date", first.date().isoformat()),
            (f"file_year_{year}_last_crash_date", last.date().isoformat()),
            (f"file_year_{year}_coverage_is_partial_by_date_bounds", str(bool(partial)).lower()),
        ])

    # Count only missing/default coded-factor entries among each plan's population.
    for col in FACTORS:
        row = conn.execute(
            f"""SELECT count(*) FILTER (WHERE {factor_unknown(col)}) AS unknown_rows,
                       count(*) FILTER (WHERE lower(trim(coalesce({col}, ''))) = 'unspecified') AS unspecified_rows,
                       count(*) FILTER (WHERE {col} IS NULL OR trim({col}) = '') AS null_or_blank_rows
                FROM crashes WHERE {population}"""
        ).fetchone()
        facts.extend([
            (f"{col}_unknown_or_default_rows_in_population", int(row[0])),
            (f"{col}_unspecified_rows_in_population", int(row[1])),
            (f"{col}_null_or_blank_rows_in_population", int(row[2])),
            (f"{col}_impossible_category_values", "not assessable: no allowed-category dictionary was supplied"),
        ])

    if option_id in (1, 2):
        all_unknown = " AND ".join(factor_unknown(col) for col in FACTORS)
        all_unknown_rows = conn.execute(
            f"SELECT count(*) FROM crashes WHERE {population} AND ({all_unknown})"
        ).fetchone()[0]
        facts.append(("population_rows_with_all_five_factors_unknown_or_default", int(all_unknown_rows)))

    if option_id == 3:
        # This is a denominator-screening check, not an outcome count.
        no_known = " AND ".join(factor_unknown(col) for col in FACTORS)
        no_known_rows = conn.execute(
            f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND ({no_known})"
        ).fetchone()[0]
        facts.append(("dated_rows_excluded_because_all_factors_are_unknown_or_default", int(no_known_rows)))

    pd.DataFrame(facts, columns=["fact", "value"]).to_csv(OUT / f"check_{option_id}.csv", index=False)

conn.close()
