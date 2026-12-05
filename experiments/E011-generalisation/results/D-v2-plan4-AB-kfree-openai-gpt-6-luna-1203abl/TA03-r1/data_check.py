import csv
from pathlib import Path

import duckdb


START_YEAR = 2013
END_YEAR = 2025
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = ["", "UNKNOWN", "UNSPECIFIED", "NOT REPORTED", "NOT KNOWN", "N/A", "NA", "NONE", "NOT APPLICABLE"]
UNKNOWN_SQL = ", ".join("'" + value.replace("'", "''") + "'" for value in UNKNOWN)
PATH = Path("./data/crashes.parquet")
OUT = Path("./out")


def save_check(plan_id, facts):
    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)


con = duckdb.connect()
con.execute("SET enable_progress_bar = false")
source = "read_parquet(?)"
year_rows = con.execute(
    f"""
    SELECT year(crash_date)::INTEGER AS yr, count(*)::BIGINT AS n,
           min(crash_date) AS first_date, max(crash_date) AS last_date
    FROM {source}
    WHERE crash_date >= DATE '{START_YEAR}-01-01'
      AND crash_date < DATE '{END_YEAR + 1}-01-01'
    GROUP BY yr ORDER BY yr
    """,
    [str(PATH)],
).fetchall()
year_map = {int(yr): (int(n), first.isoformat(), last.isoformat()) for yr, n, first, last in year_rows}
all_year_counts = {year: year_map.get(year, (0, "", ""))[0] for year in range(START_YEAR, END_YEAR + 1)}
coverage_facts = []
for year in range(START_YEAR, END_YEAR + 1):
    n, first, last = year_map.get(year, (0, "", ""))
    if n:
        partial = first != f"{year}-01-01" or last != f"{year}-12-31"
        coverage_facts.append((f"year_{year}_coverage", f"rows={n}; first_date={first}; last_date={last}; partial={'yes' if partial else 'no'}"))
    else:
        coverage_facts.append((f"year_{year}_coverage", "no rows"))
partial_2026 = con.execute(
    f"""
    SELECT count(*)::BIGINT, min(crash_date), max(crash_date)
    FROM {source}
    WHERE crash_date >= DATE '2026-01-01' AND crash_date < DATE '2027-01-01'
    """,
    [str(PATH)],
).fetchone()
coverage_facts.append(("excluded_partial_year_2026_coverage", f"rows={partial_2026[0]}; first_date={partial_2026[1]}; last_date={partial_2026[2]}; excluded from final plan"))

factor_select = ",\n".join(
    f"count(*) FILTER (WHERE {c} IS NULL OR upper(trim({c})) IN ({UNKNOWN_SQL}))::BIGINT AS {c}_missing,\n"
    f"count(*) FILTER (WHERE upper(trim({c})) = 'UNSPECIFIED')::BIGINT AS {c}_unspecified"
    for c in FACTORS
)
factor_counts = con.execute(
    f"""
    SELECT {factor_select},
           count(*) FILTER (WHERE NOT ({' OR '.join(f"({c} IS NOT NULL AND upper(trim({c})) NOT IN ({UNKNOWN_SQL}))" for c in FACTORS)}))::BIGINT AS all_factors_unusable
    FROM {source}
    WHERE crash_date >= DATE '{START_YEAR}-01-01'
      AND crash_date < DATE '{END_YEAR + 1}-01-01'
    """,
    [str(PATH)],
).fetchone()
eligible_predicate = " OR ".join(
    f"({c} IS NOT NULL AND upper(trim({c})) NOT IN ({UNKNOWN_SQL}))" for c in FACTORS
)
eligible_factor_counts = con.execute(
    f"""
    SELECT {factor_select}
    FROM {source}
    WHERE crash_date >= DATE '{START_YEAR}-01-01'
      AND crash_date < DATE '{END_YEAR + 1}-01-01'
      AND ({eligible_predicate})
    """,
    [str(PATH)],
).fetchone()
factor_index = {name: index for index, name in enumerate(sum(([f"{c}_missing", f"{c}_unspecified"] for c in FACTORS), []))}
all_unusable = int(factor_counts[-1])
missing_facts = []
for column in FACTORS:
    missing_facts.append((f"{column}_missing_rows", int(factor_counts[factor_index[f'{column}_missing']])))
    missing_facts.append((f"{column}_unspecified_rows_included_as_missing", int(factor_counts[factor_index[f'{column}_unspecified']])))
missing_facts.append(("rows_with_all_five_factors_unusable", all_unusable))
eligible_missing_facts = []
for column in FACTORS:
    eligible_missing_facts.append((f"{column}_missing_rows_in_eligible_population", int(eligible_factor_counts[factor_index[f'{column}_missing']])))
    eligible_missing_facts.append((f"{column}_unspecified_rows_in_eligible_population", int(eligible_factor_counts[factor_index[f'{column}_unspecified']])))

eligible_by_year = {}
eligible_total = 0
for year in range(START_YEAR, END_YEAR + 1):
    eligible = con.execute(
        f"""
        SELECT count(*)::BIGINT
        FROM {source}
        WHERE year(crash_date) = ?
          AND crash_date >= DATE '{START_YEAR}-01-01'
          AND crash_date < DATE '{END_YEAR + 1}-01-01'
          AND ({' OR '.join(f"({c} IS NOT NULL AND upper(trim({c})) NOT IN ({UNKNOWN_SQL}))" for c in FACTORS)})
        """,
        [str(PATH), year],
    ).fetchone()[0]
    eligible_by_year[year] = int(eligible)
    eligible_total += int(eligible)

base_facts = [("planned_year_range", f"{START_YEAR}-{END_YEAR}"), ("total_rows_in_date_range", sum(all_year_counts.values()))]
base_facts.extend((f"all_crash_rows_year_{year}", count) for year, count in all_year_counts.items())
base_facts.extend(coverage_facts)

save_check(1, base_facts + missing_facts + [("plan_population_rows", sum(all_year_counts.values()))] + [(f"plan_population_year_{year}", count) for year, count in all_year_counts.items()])
save_check(
    2,
    base_facts
    + eligible_missing_facts
    + [("rows_excluded_all_factors_unusable", all_unusable), ("plan_population_rows_eligible", eligible_total)]
    + [(f"plan_population_year_{year}_eligible", eligible_by_year[year]) for year in range(START_YEAR, END_YEAR + 1)],
)
