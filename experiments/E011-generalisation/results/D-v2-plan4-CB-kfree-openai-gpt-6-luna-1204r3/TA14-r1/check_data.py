import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
con = duckdb.connect()
source = str(ROOT / "data" / "crashes.parquet")
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, number_of_persons_killed, vehicle_type_code1, vehicle_type_code2, vehicle_type_code3, vehicle_type_code4, vehicle_type_code5 FROM read_parquet({source!r})")

years = con.execute("""
    SELECT year(crash_date) AS yr, min(crash_date) AS first_date, max(crash_date) AS last_date
    FROM crashes WHERE crash_date IS NOT NULL GROUP BY yr ORDER BY yr
""").fetchall()
year_expr = "year(crash_date)"
truck_expr = " OR ".join(
    f"upper(trim(coalesce(vehicle_type_code{i}, ''))) LIKE '%TRUCK%'" for i in range(1, 6)
)
unknown_expr = "upper(trim(coalesce({column}, ''))) IN ('', 'UNKNOWN', 'UNKN', 'UNSPECIFIED', 'NOT REPORTED', 'N/A', 'NA', 'NULL')"


def save_check(plan_id, facts):
    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)


def add_year_coverage(facts):
    for yr, first, last in years:
        facts.append((f"year_{yr}_date_coverage", f"first={first}; last={last}; partial={first.month != 1 or first.day != 1 or last.month != 12 or last.day != 31}"))


# Plan 1 uses every dated crash in each available year as its row population.
facts = []
facts.append(("crash_date_missing_all_file_rows", con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]))
facts.append(("population_rows_all_years", con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL").fetchone()[0]))
for yr, _, _ in years:
    facts.append((f"population_rows_{yr}", con.execute(f"SELECT count(*) FROM crashes WHERE {year_expr} = ?", [yr]).fetchone()[0]))
add_year_coverage(facts)
facts.append(("number_of_persons_killed_null_all_year_rows", con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND number_of_persons_killed IS NULL").fetchone()[0]))
facts.append(("number_of_persons_killed_impossible_negative_all_year_rows", con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND number_of_persons_killed < 0").fetchone()[0]))
facts.append(("number_of_persons_killed_zero_default_all_year_rows", con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND number_of_persons_killed = 0").fetchone()[0]))
for i in range(1, 6):
    col = f"vehicle_type_code{i}"
    expr = unknown_expr.format(column=col)
    facts.append((f"{col}_missing_or_unknown_all_year_rows", con.execute(f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND {expr}").fetchone()[0]))
all_codes_missing = " AND ".join(unknown_expr.format(column=f"vehicle_type_code{i}") for i in range(1, 6))
facts.append(("all_five_vehicle_type_codes_missing_or_unknown_all_year_rows", con.execute(f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND {all_codes_missing}").fetchone()[0]))
final_years = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
facts.append(("final_plan_population_rows_2013_2025", con.execute(f"SELECT count(*) FROM crashes WHERE {final_years}").fetchone()[0]))
facts.append(("final_plan_number_of_persons_killed_null_before_filter_2013_2025", con.execute(f"SELECT count(*) FROM crashes WHERE {final_years} AND number_of_persons_killed IS NULL").fetchone()[0]))
facts.append(("final_plan_number_of_persons_killed_negative_before_filter_2013_2025", con.execute(f"SELECT count(*) FROM crashes WHERE {final_years} AND number_of_persons_killed < 0").fetchone()[0]))
facts.append(("final_plan_number_of_persons_killed_zero_default_before_filter_2013_2025", con.execute(f"SELECT count(*) FROM crashes WHERE {final_years} AND number_of_persons_killed = 0").fetchone()[0]))
for i in range(1, 6):
    col = f"vehicle_type_code{i}"
    expr = unknown_expr.format(column=col)
    facts.append((f"final_plan_{col}_missing_or_unknown_all_crashes_2013_2025", con.execute(f"SELECT count(*) FROM crashes WHERE {final_years} AND {expr}").fetchone()[0]))
facts.append(("final_plan_all_five_vehicle_type_codes_missing_or_unknown_all_crashes_2013_2025", con.execute(f"SELECT count(*) FROM crashes WHERE {final_years} AND {all_codes_missing}").fetchone()[0]))
for yr in range(2013, 2026):
    year_clause = f"{year_expr} = {yr}"
    for i in range(1, 6):
        col = f"vehicle_type_code{i}"
        expr = unknown_expr.format(column=col)
        facts.append((f"final_plan_{col}_missing_or_unknown_all_crashes_{yr}", con.execute(f"SELECT count(*) FROM crashes WHERE {year_clause} AND {expr}").fetchone()[0]))
    facts.append((f"final_plan_all_five_vehicle_type_codes_missing_or_unknown_all_crashes_{yr}", con.execute(f"SELECT count(*) FROM crashes WHERE {year_clause} AND {all_codes_missing}").fetchone()[0]))
save_check(1, facts)

# Plan 2's row population is fatal crashes, but its fatality filter is checked
# across all dated rows before that filter is applied. Vehicle codes are checked
# only on the fatal-crash population in which the truck grouping is evaluated.
facts = []
facts.append(("crash_date_missing_all_file_rows", con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]))
facts.append(("population_rows_all_years_fatal_crashes", con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND number_of_persons_killed > 0").fetchone()[0]))
for yr, _, _ in years:
    facts.append((f"population_rows_{yr}_fatal_crashes", con.execute(f"SELECT count(*) FROM crashes WHERE {year_expr} = ? AND number_of_persons_killed > 0", [yr]).fetchone()[0]))
add_year_coverage(facts)
facts.append(("number_of_persons_killed_null_all_year_rows_before_filter", con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND number_of_persons_killed IS NULL").fetchone()[0]))
facts.append(("number_of_persons_killed_impossible_negative_all_year_rows_before_filter", con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND number_of_persons_killed < 0").fetchone()[0]))
facts.append(("number_of_persons_killed_zero_default_all_year_rows_before_filter", con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND number_of_persons_killed = 0").fetchone()[0]))
for i in range(1, 6):
    col = f"vehicle_type_code{i}"
    expr = unknown_expr.format(column=col)
    facts.append((f"{col}_missing_or_unknown_fatal_population_rows", con.execute(f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND number_of_persons_killed > 0 AND {expr}").fetchone()[0]))
all_codes_missing = " AND ".join(unknown_expr.format(column=f"vehicle_type_code{i}") for i in range(1, 6))
facts.append(("all_five_vehicle_type_codes_missing_or_unknown_fatal_population_rows", con.execute(f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND number_of_persons_killed > 0 AND {all_codes_missing}").fetchone()[0]))

# Final-plan checks are restricted to the complete calendar years 2013–2025.
final_years = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
facts.append(("final_plan_population_rows_2013_2025_fatal_crashes", con.execute(f"SELECT count(*) FROM crashes WHERE {final_years} AND number_of_persons_killed > 0").fetchone()[0]))
facts.append(("final_plan_number_of_persons_killed_null_before_filter_2013_2025", con.execute(f"SELECT count(*) FROM crashes WHERE {final_years} AND number_of_persons_killed IS NULL").fetchone()[0]))
facts.append(("final_plan_number_of_persons_killed_negative_before_filter_2013_2025", con.execute(f"SELECT count(*) FROM crashes WHERE {final_years} AND number_of_persons_killed < 0").fetchone()[0]))
facts.append(("final_plan_number_of_persons_killed_zero_default_before_filter_2013_2025", con.execute(f"SELECT count(*) FROM crashes WHERE {final_years} AND number_of_persons_killed = 0").fetchone()[0]))
for i in range(1, 6):
    col = f"vehicle_type_code{i}"
    expr = unknown_expr.format(column=col)
    facts.append((f"final_plan_{col}_missing_or_unknown_fatal_population_2013_2025", con.execute(f"SELECT count(*) FROM crashes WHERE {final_years} AND number_of_persons_killed > 0 AND {expr}").fetchone()[0]))
facts.append(("final_plan_all_five_vehicle_type_codes_missing_or_unknown_fatal_population_2013_2025", con.execute(f"SELECT count(*) FROM crashes WHERE {final_years} AND number_of_persons_killed > 0 AND {all_codes_missing}").fetchone()[0]))
for yr in range(2013, 2026):
    year_clause = f"{year_expr} = {yr} AND number_of_persons_killed > 0"
    for i in range(1, 6):
        col = f"vehicle_type_code{i}"
        expr = unknown_expr.format(column=col)
        facts.append((f"final_plan_{col}_missing_or_unknown_fatal_population_{yr}", con.execute(f"SELECT count(*) FROM crashes WHERE {year_clause} AND {expr}").fetchone()[0]))
    facts.append((f"final_plan_all_five_vehicle_type_codes_missing_or_unknown_fatal_population_{yr}", con.execute(f"SELECT count(*) FROM crashes WHERE {year_clause} AND {all_codes_missing}").fetchone()[0]))
save_check(2, facts)
