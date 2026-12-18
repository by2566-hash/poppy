import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]


def query(con, sql):
    return con.execute(sql).fetchall()


def write_csv(path, facts):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)


con = duckdb.connect()
parquet = str(DATA).replace("'", "''")
source = f"read_parquet('{parquet}')"

for plan_id in (1, 2):
    facts = []
    # crash_date is the sole filter/grouping field in plan 1; plan 2 also
    # groups crashes by a flag derived only from the five listed factor fields.
    date_stats = query(
        con,
        f"""SELECT count(*) FILTER (WHERE crash_date IS NULL) AS date_null_all
            FROM {source}""",
    )[0]
    facts.append(("crash_date_missing_unassignable_rows_in_file", date_stats[0]))
    facts.append(("crash_date_impossible_values", "0 (DATE type cannot encode impossible dates)"))
    facts.append(("crash_date_potential_default_dates_in_plan_years", "0 (1900-01-01 and 1970-01-01 are outside 2013-2025)"))

    years = query(
        con,
        f"""SELECT year(crash_date) AS yr, count(*) AS n,
                   min(crash_date) AS first_date, max(crash_date) AS last_date
            FROM {source}
            WHERE crash_date >= DATE '2013-01-01'
              AND crash_date < DATE '2026-01-01'
            GROUP BY yr ORDER BY yr""",
    )
    year_map = {row[0]: row[1:] for row in years}
    facts.append(("population_rows_total_2013_2025", sum(row[0] for row in year_map.values())))
    for year in range(2013, 2026):
        if year in year_map:
            n, first_date, last_date = year_map[year]
            start = f"{year}-01-01"
            end = f"{year}-12-31"
            facts.append((f"population_rows_{year}", n))
            facts.append((f"observed_date_span_{year}", f"{first_date} through {last_date}"))
            facts.append((f"calendar_year_span_partial_{year}", str(str(first_date) > start or str(last_date) < end).lower()))
        else:
            facts.append((f"population_rows_{year}", 0))
            facts.append((f"observed_date_span_{year}", "no rows"))
            facts.append((f"calendar_year_span_partial_{year}", "yes (no observations)"))

    if plan_id == 2:
        for col in FACTORS:
            # Check each grouping input in the population before applying the
            # Pavement Slippery proxy classification.
            stats = query(
                con,
                f"""SELECT
                     count(*) FILTER (WHERE {col} IS NULL),
                     count(*) FILTER (WHERE {col} IS NOT NULL AND trim({col}) = ''),
                     count(*) FILTER (WHERE {col} IS NOT NULL AND
                       regexp_matches(trim({col}), '(?i)^(unspecified|unknown|not known|n/?a|none|null)$')),
                     count(*) FILTER (WHERE {col} IS NOT NULL AND
                       lower(trim({col})) = 'other'),
                     count(*) FILTER (WHERE {col} IS NOT NULL AND
                       lower(trim({col})) = 'pavement slippery')
                   FROM {source}
                   WHERE crash_date >= DATE '2013-01-01'
                     AND crash_date < DATE '2026-01-01'""",
            )[0]
            facts.append((f"{col}_null_rows_population", stats[0]))
            facts.append((f"{col}_blank_rows_population", stats[1]))
            facts.append((f"{col}_unknown_token_rows_population", stats[2]))
            facts.append((f"{col}_other_rows_population_broad_category", stats[3]))
            facts.append((f"{col}_pavement_slippery_rows_population", stats[4]))
        all_missing = " OR ".join(
            f"({col} IS NULL OR trim({col}) = '' OR regexp_matches(trim({col}), '(?i)^(unspecified|unknown|not known|n/?a|none|null)$'))"
            for col in FACTORS
        )
        any_factor_stats = query(
            con,
            f"""SELECT count(*) FILTER (WHERE {all_missing})
                FROM {source}
                WHERE crash_date >= DATE '2013-01-01'
                  AND crash_date < DATE '2026-01-01'""",
        )[0][0]
        facts.append(("population_rows_with_at_least_one_factor_field_missing_or_unknown", any_factor_stats))

    write_csv(OUT / f"check_{plan_id}.csv", facts)
