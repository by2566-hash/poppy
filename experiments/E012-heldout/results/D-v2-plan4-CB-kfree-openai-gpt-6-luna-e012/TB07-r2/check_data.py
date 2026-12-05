import csv
import json

import duckdb


DB = duckdb.connect()
PATH = "data/crashes.parquet"
VEHICLES = [f"vehicle_type_code{i}" for i in range(1, 6)]
YEARS = list(range(2012, 2027))
UNKNOWN = ["", "UNKNOWN", "UNK", "UNKNO", "OTHER", "UN/C", "N/A", "NA", "NONE", "NOT REPORTED", "NOT KNOWN", "UNSPECIFIED"]
UNUSABLE = [v for v in UNKNOWN if v]

year_rows = DB.execute(
    "SELECT year(crash_date) AS yr, count(*) AS n, min(crash_date), max(crash_date) "
    "FROM read_parquet(?) GROUP BY yr ORDER BY yr",
    [PATH],
).fetchall()
facts = []
def add(fact, value):
    facts.append((fact, str(value)))

add("file_year_coverage", json.dumps([
    {"year": int(y), "rows": int(n), "first_date": str(first), "last_date": str(last)}
    for y, n, first, last in year_rows
], separators=(",", ":")))
date_check = DB.execute(
    "SELECT count(*) FILTER (WHERE crash_date IS NULL), min(crash_date), max(crash_date), count(*) "
    "FROM read_parquet(?)",
    [PATH],
).fetchone()
add("crash_date_missing_rows", int(date_check[0]))
add("crash_date_range_nonmissing", f"{date_check[1]} to {date_check[2]}")
add("total_rows_in_file", int(date_check[3]))
add("crash_date_impossible_values", "Not applicable: crash_date is a DATE-typed field; non-NULL values are valid calendar dates.")
for y, n, first, last in year_rows:
    add(f"rows_year_{y}", int(n))
    add(f"date_range_year_{y}", f"{first} to {last}")

for col in VEHICLES:
    # Include all labels with counts to establish which text values are placeholders,
    # abbreviations, or explicit ambulance/fire-truck codes.
    vals = DB.execute(
        f"SELECT upper(trim({col})) AS v, count(*) AS n FROM read_parquet(?) "
        "WHERE year(crash_date) BETWEEN 2012 AND 2026 GROUP BY 1 ORDER BY n DESC",
        [PATH],
    ).fetchall()
    # Counts across the rows in each year, so the final complete-year subset can be
    # read directly from these facts without inspecting outcome values.
    for y in YEARS:
        null_n = DB.execute(
            f"SELECT count(*) FROM read_parquet(?) WHERE year(crash_date)=? AND {col} IS NULL",
            [PATH, y],
        ).fetchone()[0]
        blank_n = DB.execute(
            f"SELECT count(*) FROM read_parquet(?) WHERE year(crash_date)=? AND "
            f"{col} IS NOT NULL AND trim({col})=''",
            [PATH, y],
        ).fetchone()[0]
        sentinels = [v for v in vals if v[0] in UNKNOWN and v[0] not in (None, "")]
        sentinel_n = DB.execute(
            f"SELECT count(*) FROM read_parquet(?) WHERE year(crash_date)=? AND "
            f"upper(trim({col})) IN ({','.join('?' for _ in UNKNOWN[1:])})",
            [PATH, y, *UNKNOWN[1:]],
        ).fetchone()[0]
        add(f"{col}_missing_or_unusable_year_{y}", int(null_n + blank_n + sentinel_n))
        add(f"{col}_null_year_{y}", int(null_n))
        add(f"{col}_blank_year_{y}", int(blank_n))
        add(f"{col}_placeholder_year_{y}", int(sentinel_n))
    interesting = [
        {"value": v, "rows": int(n)} for v, n in vals
        if v is not None and (v in UNKNOWN or "AMBUL" in v or "AMBU" in v or "FIRE" in v or v == "FDNY")
    ]
    add(f"{col}_placeholder_and_emergency_labels_all_years", json.dumps(interesting, separators=(",", ":")))

# The outcome is not analyzed here; this is only the required count of missing
# values in the planned injury field, by year.
for y, *_ in year_rows:
    missing = DB.execute(
        "SELECT count(*) FROM read_parquet(?) WHERE year(crash_date)=? AND number_of_persons_injured IS NULL",
        [PATH, y],
    ).fetchone()[0]
    add(f"number_of_persons_injured_missing_year_{y}", int(missing))

# Check the row-level derived grouping, still without reading or summarizing outcomes.
all_unknown_sql = " AND ".join(
    f"(upper(trim(coalesce({col},''))) IN ({','.join('?' for _ in UNUSABLE)}) "
    f"OR upper(trim(coalesce({col},'')))='FDNY' OR trim(coalesce({col},''))='')"
    for col in VEHICLES
)
emergency_sql = " OR ".join(
    f"regexp_matches(upper(trim(coalesce({col},''))), 'AMBUL|AMBU|FIRE|FDNY TRUCK')"
    for col in VEHICLES
)
any_usable_sql = " OR ".join(
    f"(trim(coalesce({col},''))<>'' AND upper(trim({col})) NOT IN ({','.join('?' for _ in UNUSABLE)}) AND upper(trim({col}))<>'FDNY')"
    for col in VEHICLES
)
params_unusable = [item for _ in VEHICLES for item in UNUSABLE]
for y, *_ in year_rows:
    grouped = DB.execute(
        f"SELECT count(*) FILTER (WHERE ({emergency_sql})) AS emergency, "
        f"count(*) FILTER (WHERE NOT ({emergency_sql}) AND ({any_usable_sql})) AS other_recorded, "
        f"count(*) FILTER (WHERE ({all_unknown_sql})) AS no_usable "
        "FROM read_parquet(?) WHERE year(crash_date)=?",
        [*params_unusable, *params_unusable, PATH, y],
    ).fetchone()
    add(f"emergency_involved_rows_year_{y}", int(grouped[0]))
    add(f"other_recorded_vehicle_rows_year_{y}", int(grouped[1]))
    add(f"no_usable_vehicle_type_rows_year_{y}", int(grouped[2]))
    missing_included = DB.execute(
        f"SELECT count(*) FROM read_parquet(?) WHERE year(crash_date)=? "
        f"AND ( {emergency_sql} OR ({any_usable_sql}) ) "
        "AND number_of_persons_injured IS NULL",
        [PATH, y, *params_unusable],
    ).fetchone()[0]
    add(f"injury_count_missing_in_groupable_rows_year_{y}", int(missing_included))
    missing_emergency = DB.execute(
        f"SELECT count(*) FROM read_parquet(?) WHERE year(crash_date)=? "
        f"AND ({emergency_sql}) AND number_of_persons_injured IS NULL",
        [PATH, y],
    ).fetchone()[0]
    missing_other = DB.execute(
        f"SELECT count(*) FROM read_parquet(?) WHERE year(crash_date)=? "
        f"AND NOT ({emergency_sql}) AND ({any_usable_sql}) "
        "AND number_of_persons_injured IS NULL",
        [PATH, y, *params_unusable],
    ).fetchone()[0]
    add(f"injury_count_missing_emergency_rows_year_{y}", int(missing_emergency))
    add(f"injury_count_missing_other_rows_year_{y}", int(missing_other))
    add(f"final_emergency_denominator_rows_year_{y}", int(grouped[0] - missing_emergency))
    add(f"final_other_denominator_rows_year_{y}", int(grouped[1] - missing_other))

add("vehicle_type_unusable_definition", "Missing/blank, UNKNOWN/UNK/UNKNO, UN/C, N/A/NA, NONE, NOT REPORTED, NOT KNOWN, UNSPECIFIED, OTHER, or the unqualified label FDNY; rows with no usable type are excluded. Explicit AMBUL/AMBU or FIRE labels (including abbreviated forms) and FDNY TRUCK are emergency-involved.")
add("vehicle_type_codebook_limitation", "Free-text vehicle labels have no supplied closed codebook, so impossible labels cannot be objectively counted; vehicle-type checks count nulls, blanks, and the listed unknown/catch-all labels as unusable.")

for i in (1, 2):
    with open(f"out/check_{i}.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
