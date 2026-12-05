import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
CHECK_YEARS = range(2012, 2027)
FINAL_YEARS = range(2013, 2026)
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN_TOKENS = ("UNKNOWN", "UNSPECIFIED", "NOT REPORTED", "NOT ENTERED", "N/A", "NA", "NONE", "OTHER")

con = duckdb.connect()
parquet_path = str(ROOT / "data" / "crashes.parquet").replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{parquet_path}')")
candidate_period = "crash_date >= DATE '2012-01-01' AND crash_date < DATE '2027-01-01'"
period = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
unknown_sql = ", ".join("'" + token.replace("'", "''") + "'" for token in UNKNOWN_TOKENS)
truck_sql = " OR ".join(f"UPPER(TRIM(CAST({c} AS VARCHAR))) LIKE '%TRUCK%'" for c in VEHICLE_COLUMNS)
unknown_any_sql = " OR ".join(f"UPPER(TRIM(CAST({c} AS VARCHAR))) IN ({unknown_sql})" for c in VEHICLE_COLUMNS)

year_rows = con.execute(
    f"""
    SELECT YEAR(crash_date) AS year, COUNT(*) AS row_count,
           MIN(crash_date) AS first_date, MAX(crash_date) AS last_date,
           COUNT(*) FILTER (WHERE {truck_sql}) AS truck_rows
    FROM crashes WHERE {candidate_period}
    GROUP BY YEAR(crash_date) ORDER BY year
    """
).fetchall()
year_map = {row[0]: row for row in year_rows}


def add_candidate_facts(facts):
    facts.append(("initial_years_considered", "2012-2026 inclusive; 2012 and 2026 checked for complete-year coverage then excluded"))
    facts.append(("final_study_period", "2013-01-01 through 2025-12-31 inclusive"))
    for year in CHECK_YEARS:
        row = year_map.get(year)
        facts.append((f"candidate_population_rows_{year}", row[1] if row else 0))
        facts.append((f"candidate_truckcoded_rows_{year}", row[4] if row else 0))
        if row:
            facts.append((f"date_coverage_{year}", f"{row[2]} through {row[3]}"))
            partial = str(row[2])[5:] != "01-01" or str(row[3])[5:] != "12-31"
            facts.append((f"partial_year_{year}", "yes" if partial else "no"))
        else:
            facts.append((f"date_coverage_{year}", "no rows"))
            facts.append((f"partial_year_{year}", "no rows"))


def add_vehicle_facts(facts, population_filter):
    for col in VEHICLE_COLUMNS:
        missing, defaultish = con.execute(
            f"""SELECT
                COUNT(*) FILTER (WHERE {col} IS NULL OR TRIM(CAST({col} AS VARCHAR)) = ''),
                COUNT(*) FILTER (WHERE UPPER(TRIM(CAST({col} AS VARCHAR))) IN ({unknown_sql}))
                FROM crashes WHERE {period} AND ({population_filter})"""
        ).fetchone()
        facts.append((f"{col}_missing_null_or_blank_rows", missing))
        facts.append((f"{col}_unknown_or_default_token_rows", defaultish))
    unknown_count = con.execute(
        f"SELECT COUNT(*) FROM crashes WHERE {period} AND ({population_filter}) AND ({unknown_any_sql})"
    ).fetchone()[0]
    facts.append(("vehicle_type_rows_with_any_unknown_or_default_token", unknown_count))


facts_all = []
add_candidate_facts(facts_all)
facts_all.append(("population_definition", "all crash rows with crash_date in the final study period; outcome values were not tabulated"))
facts_all.append(("population_rows_total", con.execute(f"SELECT COUNT(*) FROM crashes WHERE {period}").fetchone()[0]))
facts_all.append(("number_of_persons_killed_missing_rows", con.execute(f"SELECT COUNT(*) FROM crashes WHERE {period} AND number_of_persons_killed IS NULL").fetchone()[0]))
for year in FINAL_YEARS:
    row = year_map.get(year)
    facts_all.append((f"population_rows_{year}", row[1] if row else 0))
    facts_all.append((f"truckcoded_rows_{year}", row[4] if row else 0))
add_vehicle_facts(facts_all, "TRUE")

facts_truck = []
add_candidate_facts(facts_truck)
truck_final_filter = f"({truck_sql}) AND number_of_persons_killed IS NOT NULL"
facts_truck.append(("population_definition", "crash rows in the final study period with any vehicle_type_code1-5 containing TRUCK and nonmissing number_of_persons_killed; outcome values were not tabulated"))
facts_truck.append(("truckcoded_candidate_rows_total", con.execute(f"SELECT COUNT(*) FROM crashes WHERE {period} AND ({truck_sql})").fetchone()[0]))
facts_truck.append(("number_of_persons_killed_missing_rows_in_truckcoded_candidates", con.execute(f"SELECT COUNT(*) FROM crashes WHERE {period} AND ({truck_sql}) AND number_of_persons_killed IS NULL").fetchone()[0]))
facts_truck.append(("population_rows_total", con.execute(f"SELECT COUNT(*) FROM crashes WHERE {period} AND ({truck_final_filter})").fetchone()[0]))
for year in FINAL_YEARS:
    count = con.execute(f"SELECT COUNT(*) FROM crashes WHERE {period} AND YEAR(crash_date) = {year} AND ({truck_final_filter})").fetchone()[0]
    facts_truck.append((f"population_rows_{year}", count))
add_vehicle_facts(facts_truck, truck_final_filter)

for plan_id in (1, 2, 3):
    facts = facts_truck if plan_id == 3 else facts_all
    with (OUT / f"check_{plan_id}.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

print(f"Wrote targeted checks for {len(year_map)} observed years; all-crash and truck-coded populations checked separately.")
