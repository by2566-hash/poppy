import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
YEARS = range(2013, 2026)
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
INVALID = "(NULLIF(TRIM(CAST({c} AS VARCHAR)), '') IS NULL OR UPPER(TRIM(CAST({c} AS VARCHAR))) IN ('UNKNOWN', 'UNSPECIFIED', 'NOT ENTERED', 'NOT REPORTED', 'N/A', 'NA', 'NONE', 'NULL', '0', '?'))"
TAXI = "(UPPER(TRIM(CAST({c} AS VARCHAR))) LIKE '%TAXI%')"
CAR = "(REGEXP_MATCHES(UPPER(TRIM(CAST({c} AS VARCHAR))), 'PASSENGER[ -]?VEHICLE|SEDAN|STATION WAGON|SPORT UTILITY|\\bSUV\\b'))"


def write_check(option_id, facts):
    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)


con = duckdb.connect()
con.execute("SET threads=4")
source = "read_parquet(?)"
facts = []
year_rows = con.execute(
    f"SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year, COUNT(*) AS rows, "
    f"MIN(crash_date)::VARCHAR AS first_date, MAX(crash_date)::VARCHAR AS last_date "
    f"FROM {source} WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' "
    "GROUP BY year ORDER BY year",
    [str(DATA)],
).fetchall()

year_counts = {year: rows for year, rows, _, _ in year_rows}
for year in YEARS:
    facts.append((f"all crash rows in plan years, {year}", year_counts.get(year, 0)))
facts.append(("all crash rows in plan years, total", sum(year_counts.values())))
for year in YEARS:
    missing = con.execute(
        f"SELECT COUNT(*) FILTER (WHERE number_of_persons_injured IS NULL) FROM {source} "
        f"WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' "
        f"AND EXTRACT(YEAR FROM crash_date) = {year}", [str(DATA)]
    ).fetchone()[0]
    facts.append((f"all plan-year crashes: number_of_persons_injured missing, {year}", missing))
all_missing_injured = con.execute(
    f"SELECT COUNT(*) FILTER (WHERE number_of_persons_injured IS NULL) FROM {source} "
    f"WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'", [str(DATA)]
).fetchone()[0]
facts.append(("all plan-year crashes: number_of_persons_injured missing, total", all_missing_injured))
for year in YEARS:
    row = next((r for r in year_rows if r[0] == year), None)
    if row is None:
        facts.append((f"year coverage, {year}", "no rows"))
    else:
        _, _, first_date, last_date = row
        complete = first_date == f"{year}-01-01" and last_date == f"{year}-12-31"
        facts.append((f"year coverage, {year}", f"{first_date} through {last_date}; {'full calendar year' if complete else 'partial calendar-year coverage'}"))

taxi_match = " OR ".join(TAXI.format(c=c) for c in VEHICLE_COLUMNS)
car_match = " OR ".join(CAR.format(c=c) for c in VEHICLE_COLUMNS)
any_match = f"(({taxi_match}) OR ({car_match}))"
base_where = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
missing_injury_unmatched = con.execute(
    f"SELECT COUNT(*) FILTER (WHERE number_of_persons_injured IS NULL) FROM {source} "
    f"WHERE {base_where} AND NOT COALESCE({any_match}, FALSE)", [str(DATA)]
).fetchone()[0]
facts.append(("rows with missing number_of_persons_injured and neither group code, total", missing_injury_unmatched))
for column in VEHICLE_COLUMNS:
    invalid = INVALID.format(c=column)
    total, sentinel = con.execute(
        f"SELECT COUNT(*), COUNT(*) FILTER (WHERE {invalid}) FROM {source} WHERE {base_where}", [str(DATA)]
    ).fetchone()
    facts.append((f"{column} rows missing/unknown/default in all plan-year crashes (before vehicle-group filter)", sentinel))
    # Also inspect this grouping column within the selected union population.
    selected, selected_sentinel = con.execute(
        f"SELECT COUNT(*), COUNT(*) FILTER (WHERE {invalid}) FROM {source} WHERE {base_where} AND {any_match}", [str(DATA)]
    ).fetchone()
    facts.append((f"{column} rows missing/unknown/default within taxi-or-car-involved population", selected_sentinel))

for group, match in (("taxi", taxi_match), ("passenger-car", car_match)):
    counts = con.execute(
        f"SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year, COUNT(*) FROM {source} "
        f"WHERE {base_where} AND ({match}) GROUP BY year ORDER BY year", [str(DATA)]
    ).fetchall()
    count_by_year = dict(counts)
    complete_rows = 0
    missing_rows = 0
    for year in YEARS:
        group_rows = count_by_year.get(year, 0)
        missing_in_year = con.execute(
            f"SELECT COUNT(*) FILTER (WHERE number_of_persons_injured IS NULL) FROM {source} "
            f"WHERE {base_where} AND EXTRACT(YEAR FROM crash_date) = {year} AND ({match})", [str(DATA)]
        ).fetchone()[0]
        facts.append((f"{group}-involved crash rows, {year}", group_rows))
        facts.append((f"{group} population: rows with number_of_persons_injured missing, {year}", missing_in_year))
        facts.append((f"{group} outcome-complete crash rows, {year}", group_rows - missing_in_year))
        missing_rows += missing_in_year
        complete_rows += group_rows - missing_in_year
    facts.append((f"{group}-involved crash rows, total", sum(count_by_year.values())))
    facts.append((f"{group} outcome-complete crash rows, total", complete_rows))
    facts.append((f"{group} rows with number_of_persons_injured missing, total", missing_rows))
    for column in VEHICLE_COLUMNS:
        invalid = INVALID.format(c=column)
        n = con.execute(
            f"SELECT COUNT(*) FILTER (WHERE {invalid}) FROM {source} WHERE {base_where} AND ({match})", [str(DATA)]
        ).fetchone()[0]
        facts.append((f"{group} population: {column} missing/unknown/default rows", n))
    missing_injured = con.execute(
        f"SELECT COUNT(*) FILTER (WHERE number_of_persons_injured IS NULL) FROM {source} "
        f"WHERE {base_where} AND ({match})", [str(DATA)]
    ).fetchone()[0]
    facts.append((f"{group} population: rows with number_of_persons_injured missing", missing_injured))

write_check(1, facts)
write_check(2, facts)
print(f"Wrote checks for {len(facts)} facts per option.")
