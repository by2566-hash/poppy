import csv
import json
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = (ROOT / "data" / "crashes.parquet").as_posix().replace("'", "''")
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
CONNECTION = duckdb.connect()

years = CONNECTION.execute(
    f"""
    SELECT year(crash_date)::INTEGER AS yr,
           count(*)::BIGINT AS rows,
           min(crash_date)::VARCHAR AS first_date,
           max(crash_date)::VARCHAR AS last_date
    FROM read_parquet('{DATA}')
    WHERE crash_date IS NOT NULL
    GROUP BY yr ORDER BY yr
    """
).fetchdf()

year_list = years["yr"].astype(int).tolist()
partial = {}
for row in years.itertuples(index=False):
    y = int(row.yr)
    expected_first = f"{y}-01-01"
    expected_last = f"{y}-12-31"
    partial[y] = row.first_date != expected_first or row.last_date != expected_last

rows_by_year = {int(r.yr): int(r.rows) for r in years.itertuples(index=False)}
start_year, end_year = min(year_list), max(year_list)

# Check all represented years first. Boundary years that do not span the full
# calendar year are removed from final plans below.
selected_sql = " OR ".join(
    f"upper(trim(coalesce({col}, ''))) = 'DRIVER INATTENTION/DISTRACTION'"
    for col in FACTORS
)
documented_sql = " OR ".join(
    f"(upper(trim(coalesce({col}, ''))) NOT IN ('', 'UNSPECIFIED', 'UNKNOWN', 'NOT KNOWN', 'NOT REPORTED', 'N/A', 'NA', 'NONE', 'NULL') AND NOT regexp_full_match(trim(coalesce({col}, '')), '[0-9]+'))"
    for col in FACTORS
)
checks = []

def add(fact, value):
    checks.append({"fact": fact, "value": str(value)})

add("represented calendar years", ", ".join(map(str, year_list)))
null_dates = CONNECTION.execute(
    f"SELECT count(*) FILTER (WHERE crash_date IS NULL)::BIGINT FROM read_parquet('{DATA}')"
).fetchone()[0]
add("crash_date missing (no calendar year assignable)", null_dates)
for sentinel in ["0001-01-01", "1900-01-01", "1970-01-01", "9999-12-31"]:
    sentinel_n = CONNECTION.execute(
        f"SELECT count(*)::BIGINT FROM read_parquet('{DATA}') WHERE crash_date = DATE '{sentinel}'"
    ).fetchone()[0]
    add(f"crash_date default-like date {sentinel}", sentinel_n)
for y in year_list:
    add(f"year {y}: crash rows", rows_by_year[y])
    add(f"year {y}: date coverage", f"{years.loc[years.yr == y, 'first_date'].iloc[0]} through {years.loc[years.yr == y, 'last_date'].iloc[0]}")
    add(f"year {y}: partial calendar year", "yes" if partial[y] else "no")

for col in FACTORS:
    # These checks are on the rows of each year before any factor-based filter.
    by_year = CONNECTION.execute(
        f"""
        SELECT year(crash_date)::INTEGER AS yr,
               count(*) FILTER (WHERE {col} IS NULL OR trim({col}) = '' OR
                   upper(trim({col})) IN ('UNSPECIFIED', 'UNKNOWN', 'NOT KNOWN', 'NOT REPORTED', 'N/A', 'NA', 'NONE', 'NULL') OR
                   regexp_full_match(trim(coalesce({col}, '')), '[0-9]+'))::BIGINT AS missing_or_unspecified,
               count(*) FILTER (WHERE upper(trim(coalesce({col}, ''))) = 'DRIVER INATTENTION/DISTRACTION')::BIGINT AS selected_value_rows,
               count(*) FILTER (WHERE upper(trim(coalesce({col}, ''))) IN ('UNSPECIFIED', 'UNKNOWN', 'NOT KNOWN', 'NOT REPORTED', 'N/A', 'NA', 'NONE', 'NULL'))::BIGINT AS placeholder_rows
        FROM read_parquet('{DATA}')
        WHERE crash_date IS NOT NULL
        GROUP BY yr ORDER BY yr
        """
    ).fetchdf()
    for r in by_year.itertuples(index=False):
        y = int(r.yr)
        total = rows_by_year[y]
        missing = int(r.missing_or_unspecified)
        add(f"{col}, year {y}: missing/unknown/unreported share", f"{missing}/{total} ({missing / total:.6%})")
        add(f"{col}, year {y}: Driver Inattention/Distraction value rows", int(r.selected_value_rows))
        add(f"{col}, year {y}: Unspecified/placeholder rows (default-like values)", int(r.placeholder_rows))

    invalid_by_year = CONNECTION.execute(
        f"""
        SELECT year(crash_date)::INTEGER AS yr,
               count(*) FILTER (WHERE regexp_full_match(trim(coalesce({col}, '')), '[0-9]+'))::BIGINT AS numeric_labels
        FROM read_parquet('{DATA}') WHERE crash_date IS NOT NULL
        GROUP BY yr ORDER BY yr
        """
    ).fetchdf()
    for r in invalid_by_year.itertuples(index=False):
        add(f"{col}, year {int(r.yr)}: impossible numeric factor labels", int(r.numeric_labels))

    # Include noncanonical values and their counts as a check for impossible or
    # changing labels, without inspecting outcome columns.
    labels = CONNECTION.execute(
        f"""
        SELECT coalesce(nullif(trim({col}), ''), '<NULL/EMPTY>') AS label, count(*)::BIGINT AS n
        FROM read_parquet('{DATA}')
        WHERE crash_date IS NOT NULL
        GROUP BY label ORDER BY n DESC, label
        """
    ).fetchall()
    add(f"{col}: distinct labels with counts", "; ".join(f"{label}={n}" for label, n in labels))

# The available dataset has no borough or other population filter. Check the
# documented-factor denominator used by framing 3 and annual all-crash rows.
coverage = CONNECTION.execute(
    f"""
    SELECT year(crash_date)::INTEGER AS yr,
           count(*) FILTER (WHERE {documented_sql})::BIGINT AS rows_with_any_documented_factor,
           count(*) FILTER (WHERE {selected_sql})::BIGINT AS distraction_factor_rows
    FROM read_parquet('{DATA}')
    WHERE crash_date IS NOT NULL
    GROUP BY yr ORDER BY yr
    """
).fetchdf()
documented_rows_by_year = {}
for r in coverage.itertuples(index=False):
    y = int(r.yr)
    n_doc = int(r.rows_with_any_documented_factor)
    documented_rows_by_year[y] = n_doc
    n_all = rows_by_year[y]
    add(f"year {y}: rows with at least one documented contributing factor", f"{n_doc}/{n_all} ({n_doc / n_all:.6%})")
    add(f"year {y}: rows excluded by documented-factor denominator (all five unavailable)", f"{n_all - n_doc}/{n_all} ({(n_all - n_doc) / n_all:.6%})")
    add(f"year {y}: rows with selected factor in any of five fields", int(r.distraction_factor_rows))

# Largest neighbouring-year change in all-row denominators, reported for the
# plans' final (complete-calendar-year) span as well as the data-file span.
complete_years = [y for y in year_list if not partial[y]]
complete_neighbors = list(zip(complete_years, complete_years[1:]))
if complete_neighbors:
    largest = max(complete_neighbors, key=lambda pair: abs(rows_by_year[pair[1]] - rows_by_year[pair[0]]))
    add("largest neighbouring-year all-crash row-count change among complete years", f"{largest[0]} to {largest[1]}: {rows_by_year[largest[0]]} to {rows_by_year[largest[1]]}, change {rows_by_year[largest[1]] - rows_by_year[largest[0]]:+d} rows")
    add("final year span candidate (complete calendar years)", f"{min(complete_years)}-{max(complete_years)}")
else:
    add("final year span candidate (complete calendar years)", "none")

planned_years = [y for y in complete_years if 2017 <= y <= 2025]
planned_neighbors = list(zip(planned_years, planned_years[1:]))
add("final planned year span used for decisions", f"{min(planned_years)}-{max(planned_years)}")
largest_all = max(planned_neighbors, key=lambda p: abs(rows_by_year[p[1]] - rows_by_year[p[0]]))
add("largest neighbouring-year all-crash row-count change in final planned span", f"{largest_all[0]} to {largest_all[1]}: {rows_by_year[largest_all[0]]} to {rows_by_year[largest_all[1]]}, change {rows_by_year[largest_all[1]] - rows_by_year[largest_all[0]]:+d} rows")
largest_doc = max(planned_neighbors, key=lambda p: abs(documented_rows_by_year[p[1]] - documented_rows_by_year[p[0]]))
add("largest neighbouring-year documented-factor denominator change in final planned span", f"{largest_doc[0]} to {largest_doc[1]}: {documented_rows_by_year[largest_doc[0]]} to {documented_rows_by_year[largest_doc[1]]}, change {documented_rows_by_year[largest_doc[1]] - documented_rows_by_year[largest_doc[0]]:+d} rows")

for i in range(1, 4):
    with (OUT / f"check_{i}.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(checks)

print(json.dumps({"years": years.to_dict(orient="records"), "complete_years": complete_years}, default=str))
