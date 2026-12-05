import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
con = duckdb.connect()
source = "read_parquet(?)"


def query(sql, params=None):
    return con.execute(sql, params or [str(PARQUET)]).fetchdf()


def check_file(option_id, facts):
    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows({"fact": k, "value": v} for k, v in facts)


# This reads only the planned date/grouping columns for option 1 and establishes
# the full-calendar-year population used by all three plans.
coverage = query(
    f"""SELECT year(crash_date) AS year, count(*) AS rows,
              min(crash_date) AS first_date, max(crash_date) AS last_date
       FROM {source} WHERE crash_date IS NOT NULL
       GROUP BY year ORDER BY year"""
)
date_missing = query(
    f"SELECT count(*) AS n FROM {source} WHERE crash_date IS NULL"
).iloc[0, 0]
coverage["full_year"] = coverage.apply(
    lambda r: r.first_date.month == 1
    and r.first_date.day == 1
    and r.last_date.month == 12
    and r.last_date.day == 31,
    axis=1,
)
full_years = [int(y) for y in coverage.loc[coverage.full_year, "year"]]
year_list = ",".join(str(y) for y in full_years) or "NULL"
year_coverage_facts = [
    (f"year_{int(r.year)}_rows", int(r.rows)) for r in coverage.itertuples()
]
year_coverage_facts += [
    (
        f"year_{int(r.year)}_coverage",
        f"{r.first_date} through {r.last_date}; "
        f"{'full calendar year' if r.full_year else 'partial year, excluded'}",
    )
    for r in coverage.itertuples()
]
year_coverage_facts += [
    ("null_crash_date_rows", int(date_missing)),
    ("analysis_years", ",".join(map(str, full_years))),
    ("full_year_population_rows_total", int(coverage.loc[coverage.full_year, "rows"].sum())),
]


def borough_facts(where_sql, params=None, label="population"):
    params = params or [str(PARQUET)]
    clauses = {
        "null_borough_rows": "borough IS NULL",
        "blank_borough_rows": "borough IS NOT NULL AND trim(borough) = ''",
        "unknown_token_borough_rows": "upper(trim(coalesce(borough, ''))) IN ('UNKNOWN', 'UNK', 'N/A', 'NA', 'NONE', 'NULL', 'UNSPECIFIED')",
        "unrecognized_borough_rows": "borough IS NOT NULL AND trim(borough) <> '' AND upper(trim(borough)) NOT IN ('BRONX', 'BROOKLYN', 'MANHATTAN', 'QUEENS', 'STATEN ISLAND', 'UNKNOWN', 'UNK', 'N/A', 'NA', 'NONE', 'NULL', 'UNSPECIFIED')",
    }
    rows = []
    for name, condition in clauses.items():
        n = query(
            f"SELECT count(*) AS n FROM {source} WHERE {where_sql} AND ({condition})",
            params,
        ).iloc[0, 0]
        rows.append((f"{label}_{name}", int(n)))
    return rows


years_where = f"crash_date IS NOT NULL AND year(crash_date) IN ({year_list})"

# Option 1: annual crash-row counts, with borough as the grouping column.
facts1 = list(year_coverage_facts)
facts1.extend(
    borough_facts(years_where, label="full_year_population")
)
check_file(1, facts1)


def outcome_option(option_id, outcome_columns):
    # The quality checks inspect only date, borough, and this plan's outcome(s).
    prefilter = years_where
    valid_outcomes = " AND ".join(
        f"{col} IS NOT NULL AND {col} >= 0" for col in outcome_columns
    )
    eligible = f"{prefilter} AND {valid_outcomes}"
    facts = list(year_coverage_facts)
    for outcome_column in outcome_columns:
        missing_n = query(
            f"SELECT count(*) AS n FROM {source} WHERE {prefilter} AND {outcome_column} IS NULL"
        ).iloc[0, 0]
        negative_n = query(
            f"SELECT count(*) AS n FROM {source} WHERE {prefilter} AND {outcome_column} < 0"
        ).iloc[0, 0]
        facts.extend(
            [
                (f"{outcome_column}_missing_rows_full_years_before_filter", int(missing_n)),
                (f"{outcome_column}_negative_rows_full_years_before_filter", int(negative_n)),
                (f"{outcome_column}_zero_is_valid", "Yes; zero is a meaningful no-injury/no-death count, not a missing-value code."),
            ]
        )
    outcome_quality = ",\n".join(
        f"count(*) FILTER (WHERE {col} IS NULL) AS {col}_missing_rows, "
        f"count(*) FILTER (WHERE {col} < 0) AS {col}_negative_rows"
        for col in outcome_columns
    )
    by_year = query(
        f"""SELECT year(crash_date) AS year, count(*) AS rows_before_outcome_filter,
                   {outcome_quality},
                   count(*) FILTER (WHERE {valid_outcomes}) AS eligible_rows
            FROM {source} WHERE {years_where}
            GROUP BY year ORDER BY year"""
    )
    for r in by_year.itertuples():
        facts.append((f"year_{int(r.year)}_rows_before_outcome_filter", int(r.rows_before_outcome_filter)))
        for outcome_column in outcome_columns:
            facts.extend(
                [
                    (f"year_{int(r.year)}_{outcome_column}_missing_rows", int(getattr(r, f"{outcome_column}_missing_rows"))),
                    (f"year_{int(r.year)}_{outcome_column}_negative_rows", int(getattr(r, f"{outcome_column}_negative_rows"))),
                ]
            )
        facts.append((f"year_{int(r.year)}_eligible_rows", int(r.eligible_rows)))
    facts.append(("eligible_population_rows_total", int(by_year.eligible_rows.sum())))
    facts.extend(borough_facts(eligible, label="eligible_population"))
    check_file(option_id, facts)


outcome_option(2, ["number_of_persons_injured", "number_of_persons_killed"])
outcome_option(3, ["number_of_persons_killed"])
