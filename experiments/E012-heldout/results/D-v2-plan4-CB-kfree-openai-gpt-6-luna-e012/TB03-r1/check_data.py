import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
con = duckdb.connect()
con.execute("SET threads = 4")

# The initial plans use every year present, before the checks decide whether
# either boundary year is incomplete. Only planned location and outcome fields
# are inspected here; injury/death outcomes are checked only for NULL counts.
years = con.execute(
    """
    SELECT year(crash_date) AS yr, count(*) AS rows,
           min(crash_date) AS first_date, max(crash_date) AS last_date
    FROM read_parquet(?)
    GROUP BY yr ORDER BY yr
    """,
    [str(DATA)],
).fetchall()

street_fields = ["cross_street_name", "on_street_name"]
outcome_fields = ["number_of_persons_injured", "number_of_persons_killed"]
missing_tokens = "'unknown', 'unk', 'unspecified', 'n/a', 'na', 'none', 'not provided', 'not known', 'null', 'not available', 'not entered', 'not applicable', 'no street', 'no name', 'no cross street', '0', '-', '?'"
missing_expr = f"(col IS NULL OR trim(CAST(col AS VARCHAR)) = '' OR lower(trim(CAST(col AS VARCHAR))) IN ({missing_tokens}))"
offstreet_tokens = "'off street', 'off-street', 'off road', 'off-road', 'parking lot'"
loc_missing_cross = f"({missing_expr.replace('col', 'cross_street_name')} OR lower(trim(CAST(cross_street_name AS VARCHAR))) IN ({offstreet_tokens}))"
loc_missing_on = f"({missing_expr.replace('col', 'on_street_name')} OR lower(trim(CAST(on_street_name AS VARCHAR))) IN ({offstreet_tokens}))"
facts = []

def add(fact, value):
    facts.append({"fact": fact, "value": value})

add("observed_years", ",".join(str(row[0]) for row in years))
for year, rows, first_date, last_date in years:
    add(f"rows_{year}", rows)
    add(f"observed_dates_{year}", f"{first_date} through {last_date}")
    expected_end = con.execute("SELECT make_date(?, 12, 31)", [year]).fetchone()[0]
    expected_start = con.execute("SELECT make_date(?, 1, 1)", [year]).fetchone()[0]
    partial = first_date > expected_start or last_date < expected_end
    add(f"partial_year_{year}", "yes: observed dates do not span Jan 1–Dec 31" if partial else "no: observed dates span the full calendar year")

year_list = [row[0] for row in years]
min_year, max_year = min(year_list), max(year_list)
partial_years = [str(y) for y, _, first_date, last_date in years
                 if first_date > con.execute("SELECT make_date(?, 1, 1)", [y]).fetchone()[0]
                 or last_date < con.execute("SELECT make_date(?, 12, 31)", [y]).fetchone()[0]]
final_start, final_end = max(min_year + 1, 2016), max_year - 1
where_years = f"year(crash_date) BETWEEN {min_year} AND {max_year}"
where_final = f"year(crash_date) BETWEEN {final_start} AND {final_end}"
add("rows_all_plan_years", con.execute(
    f"SELECT count(*) FROM read_parquet(?) WHERE {where_years}", [str(DATA)]
).fetchone()[0])

# Record location-group counts on all candidate plan years. These are row
# counts only; they support the post-check decision about comparable years.
for year in year_list:
    for group, condition in [
        ("intersection", f"NOT ({loc_missing_cross})"),
        ("midblock_proxy", f"({loc_missing_cross}) AND NOT ({loc_missing_on})"),
        ("unknown_other", f"({loc_missing_cross}) AND ({loc_missing_on})"),
    ]:
        rows = con.execute(
            f"SELECT count(*) FROM read_parquet(?) WHERE year(crash_date) = {year} AND {condition}",
            [str(DATA)],
        ).fetchone()[0]
        add(f"candidate_location_rows_{group}_{year}", rows)

add("final_plan_years", f"{final_start}–{final_end}; excludes observed partial boundary years")
add("rows_final_plan_years", con.execute(
    f"SELECT count(*) FROM read_parquet(?) WHERE {where_final}", [str(DATA)]
).fetchone()[0])

for year in range(final_start, final_end + 1):
    rows = con.execute(
        f"SELECT count(*) FROM read_parquet(?) WHERE year(crash_date) = {year}", [str(DATA)]
    ).fetchone()[0]
    add(f"final_rows_{year}_all_crashes", rows)

for field in street_fields:
    count = con.execute(
        f"SELECT count(*) FROM read_parquet(?) WHERE {where_final} AND {missing_expr.replace('col', field)}",
        [str(DATA)],
    ).fetchone()[0]
    add(f"{field}_missing_or_placeholder_rows_final_years", count)
    blank = con.execute(
        f"SELECT count(*) FROM read_parquet(?) WHERE {where_final} AND ({field} IS NULL OR trim(CAST({field} AS VARCHAR)) = '')",
        [str(DATA)],
    ).fetchone()[0]
    add(f"{field}_null_or_blank_rows_final_years", blank)
    offstreet = con.execute(
        f"SELECT count(*) FROM read_parquet(?) WHERE {where_final} AND lower(trim(CAST({field} AS VARCHAR))) IN ({offstreet_tokens})",
        [str(DATA)],
    ).fetchone()[0]
    add(f"{field}_offstreet_or_other_location_values_final_years", offstreet)
    markers = con.execute(
        f"SELECT lower(trim(CAST({field} AS VARCHAR))) AS marker, count(*) FROM read_parquet(?) WHERE {where_final} AND {field} IS NOT NULL AND trim(CAST({field} AS VARCHAR)) <> '' AND lower(trim(CAST({field} AS VARCHAR))) IN ({missing_tokens}) GROUP BY 1 ORDER BY 1",
        [str(DATA)],
    ).fetchall()
    for marker, marker_rows in markers:
        add(f"{field}_placeholder_{marker}_rows_final_years", marker_rows)

unknown_location = con.execute(
    f"SELECT count(*) FROM read_parquet(?) WHERE {where_final} AND {loc_missing_cross} AND {loc_missing_on}",
    [str(DATA)],
).fetchone()[0]
add("rows_location_unclassified_final_years", unknown_location)

for field in outcome_fields:
    count = con.execute(
        f"SELECT count(*) FROM read_parquet(?) WHERE {where_final} AND {field} IS NULL",
        [str(DATA)],
    ).fetchone()[0]
    add(f"{field}_missing_rows_only_final_years", count)

either_missing = "number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL"
add("rows_missing_any_outcome_final_years", con.execute(
    f"SELECT count(*) FROM read_parquet(?) WHERE {where_final} AND ({either_missing})", [str(DATA)]
).fetchone()[0])
for year in range(final_start, final_end + 1):
    for group, condition in [
        ("intersection", f"NOT ({loc_missing_cross})"),
        ("midblock_proxy", f"({loc_missing_cross}) AND NOT ({loc_missing_on})"),
        ("unknown_other", f"({loc_missing_cross}) AND ({loc_missing_on})"),
    ]:
        rows = con.execute(
            f"SELECT count(*) FROM read_parquet(?) WHERE year(crash_date) = {year} AND NOT ({either_missing}) AND {condition}",
            [str(DATA)],
        ).fetchone()[0]
        add(f"eligible_denominator_{group}_{year}", rows)

add("boundary_years_observed_as_partial", ",".join(partial_years) if partial_years else "none")

for plan_id in (1, 2):
    path = OUT / f"check_{plan_id}.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(facts)

print(f"Checked {len(years)} years ({min_year}–{max_year}); wrote check_1.csv and check_2.csv")
