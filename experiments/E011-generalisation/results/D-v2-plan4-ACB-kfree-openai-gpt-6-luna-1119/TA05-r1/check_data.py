import csv
import duckdb


OUT = "out"
PATH = "data/crashes.parquet"
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
VALUE_COLS = ["number_of_persons_injured", "number_of_persons_killed"]
DEFAULTS = {"", "UNKNOWN", "UNK", "UNKN", "N/A", "NA", "NOT REPORTED", "UNSPECIFIED", "OTHER", "UN/C"}
UNKNOWN_CODES = {"UNKNOWN", "UNK", "UNKN", "N/A", "NA", "NOT REPORTED", "UNSPECIFIED", "UN/C"}

db = duckdb.connect()
facts = []


def add(fact, value):
    facts.append((fact, value))


quoted_types = ", ".join(TYPE_COLS)
quoted_values = ", ".join(VALUE_COLS)
db.execute(f"CREATE TEMP VIEW d AS SELECT crash_date, {quoted_types}, {quoted_values} FROM read_parquet('{PATH}')")
years = db.execute("SELECT year(crash_date) AS y, count(*) AS n, min(crash_date), max(crash_date) FROM d GROUP BY y ORDER BY y").fetchall()
for year, n, first, last in years:
    add(f"all_crash_rows_{year}", n)
    add(f"date_coverage_{year}", f"{first} through {last}")
    add(f"partial_year_{year}", first.month != 1 or first.day != 1 or last.month != 12 or last.day != 31)

where_years = "TRUE"  # Every calendar year represented in the file is in scope.
for col in TYPE_COLS:
    missing = db.execute(f"SELECT count(*) FROM d WHERE {where_years} AND ({col} IS NULL OR trim({col}) = '')").fetchone()[0]
    defaults = db.execute(f"SELECT count(*) FROM d WHERE {where_years} AND upper(trim(coalesce({col}, ''))) IN ({', '.join(repr(x) for x in sorted(DEFAULTS))})").fetchone()[0]
    add(f"{col}_missing_or_empty_rows", missing)
    add(f"{col}_default_or_missing_rows", defaults)
    unknowns = db.execute(f"SELECT count(*) FROM d WHERE upper(trim(coalesce({col}, ''))) IN ({', '.join(repr(x) for x in sorted(UNKNOWN_CODES))})").fetchone()[0]
    add(f"{col}_unknown_code_rows", unknowns)
    vals = db.execute(f"SELECT coalesce(nullif(trim({col}), ''), '<NULL/EMPTY>') AS v, count(*) FROM d WHERE {where_years} GROUP BY v ORDER BY count(*) DESC, v").fetchall()
    for val, count in vals:
        add(f"{col}_value_count::{val}", count)

# Tentative label rules from the plan: explicit SUV/Sport Utility wording and
# explicit sedan/passenger-car wording, with SUV wording taking precedence.
suv_checks = [f"(upper(coalesce({c}, '')) LIKE '%SUV%' OR upper(coalesce({c}, '')) LIKE '%SPORT UTILITY%')" for c in TYPE_COLS]
car_checks = [f"((upper(coalesce({c}, '')) LIKE '%SEDAN%' OR upper(trim(coalesce({c}, ''))) IN ('CAR', 'PASSENGER VEHICLE', 'AUTOMOBILE')) AND NOT (upper(coalesce({c}, '')) LIKE '%SUV%' OR upper(coalesce({c}, '')) LIKE '%SPORT UTILITY%'))" for c in TYPE_COLS]
suv_any = "(" + " OR ".join(suv_checks) + ")"
car_any = "(" + " OR ".join(car_checks) + ")"
db.execute(f"CREATE TEMP VIEW c AS SELECT *, {suv_any} AS suv, {car_any} AS regular_car FROM d")
db.execute("CREATE TEMP VIEW target AS SELECT * FROM c WHERE suv OR regular_car")
db.execute("CREATE TEMP VIEW d_final AS SELECT * FROM d WHERE year(crash_date) BETWEEN 2013 AND 2025")
db.execute(f"CREATE TEMP VIEW c_final AS SELECT *, {suv_any} AS suv, {car_any} AS regular_car FROM d_final")
db.execute("CREATE TEMP VIEW target_final AS SELECT * FROM c_final WHERE suv OR regular_car")
db.execute("CREATE TEMP VIEW exclusive_final AS SELECT * FROM c_final WHERE suv <> regular_car")
add("final_years_all_crash_rows", db.execute("SELECT count(*) FROM d_final").fetchone()[0])
for col in TYPE_COLS:
    missing = db.execute(f"SELECT count(*) FROM d_final WHERE {col} IS NULL OR trim({col}) = ''").fetchone()[0]
    defaults = db.execute(f"SELECT count(*) FROM d_final WHERE upper(trim(coalesce({col}, ''))) IN ({', '.join(repr(x) for x in sorted(DEFAULTS))})").fetchone()[0]
    unknowns = db.execute(f"SELECT count(*) FROM d_final WHERE upper(trim(coalesce({col}, ''))) IN ({', '.join(repr(x) for x in sorted(UNKNOWN_CODES))})").fetchone()[0]
    add(f"final_years_{col}_missing_or_empty_rows", missing)
    add(f"final_years_{col}_default_or_missing_rows", defaults)
    add(f"final_years_{col}_unknown_code_rows", unknowns)
for label, condition in [("SUV", "suv"), ("regular_car", "regular_car"), ("either_class", "suv OR regular_car")]:
    add(f"population_rows_{label}", db.execute(f"SELECT count(*) FROM c WHERE {condition}").fetchone()[0])
    for year, n in db.execute(f"SELECT year(crash_date), count(*) FROM c WHERE {condition} GROUP BY 1 ORDER BY 1").fetchall():
        add(f"population_rows_{label}_{year}", n)
    n_final = db.execute(f"SELECT count(*) FROM c_final WHERE {condition}").fetchone()[0]
    add(f"final_years_population_rows_{label}", n_final)
    for year, n in db.execute(f"SELECT year(crash_date), count(*) FROM c_final WHERE {condition} GROUP BY 1 ORDER BY 1").fetchall():
        add(f"final_years_population_rows_{label}_{year}", n)

for col in TYPE_COLS:
    n_missing = db.execute(f"SELECT count(*) FROM target WHERE {col} IS NULL OR trim({col}) = ''").fetchone()[0]
    n_default = db.execute(f"SELECT count(*) FROM target WHERE upper(trim(coalesce({col}, ''))) IN ({', '.join(repr(x) for x in sorted(DEFAULTS))})").fetchone()[0]
    add(f"group_population_{col}_missing_or_empty_rows", n_missing)
    add(f"group_population_{col}_default_or_missing_rows", n_default)
    final_missing = db.execute(f"SELECT count(*) FROM target_final WHERE {col} IS NULL OR trim({col}) = ''").fetchone()[0]
    final_default = db.execute(f"SELECT count(*) FROM target_final WHERE upper(trim(coalesce({col}, ''))) IN ({', '.join(repr(x) for x in sorted(DEFAULTS))})").fetchone()[0]
    add(f"final_years_group_population_{col}_missing_or_empty_rows", final_missing)
    add(f"final_years_group_population_{col}_default_or_missing_rows", final_default)

for label, condition in [("both_classes", "suv AND regular_car"), ("no_class_match", "NOT suv AND NOT regular_car")]:
    add(f"population_rows_{label}", db.execute(f"SELECT count(*) FROM c WHERE {condition}").fetchone()[0])
    for year, n in db.execute(f"SELECT year(crash_date), count(*) FROM c WHERE {condition} GROUP BY 1 ORDER BY 1").fetchall():
        add(f"population_rows_{label}_{year}", n)
    add(f"final_years_population_rows_{label}", db.execute(f"SELECT count(*) FROM c_final WHERE {condition}").fetchone()[0])

for label, condition in [("SUV_only", "suv AND NOT regular_car"), ("regular_car_only", "regular_car AND NOT suv")]:
    add(f"final_years_exclusive_population_rows_{label}", db.execute(f"SELECT count(*) FROM c_final WHERE {condition}").fetchone()[0])
    for year, n in db.execute(f"SELECT year(crash_date), count(*) FROM c_final WHERE {condition} GROUP BY 1 ORDER BY 1").fetchall():
        add(f"final_years_exclusive_population_rows_{label}_{year}", n)
        missing_injury = db.execute(f"SELECT count(*) FROM c_final WHERE ({condition}) AND year(crash_date) = {year} AND number_of_persons_injured IS NULL").fetchone()[0]
        add(f"final_years_exclusive_{label}_injury_missing_rows_{year}", missing_injury)
        add(f"final_years_plan1_eligible_rows_{label}_{year}", n - missing_injury)
        missing_any = db.execute(f"SELECT count(*) FROM c_final WHERE ({condition}) AND year(crash_date) = {year} AND (number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL)").fetchone()[0]
        add(f"final_years_exclusive_{label}_either_outcome_missing_rows_{year}", missing_any)
        add(f"final_years_plan2_eligible_rows_{label}_{year}", n - missing_any)
    for col in VALUE_COLS:
        n_final_missing = db.execute(f"SELECT count(*) FROM c_final WHERE ({condition}) AND {col} IS NULL").fetchone()[0]
        add(f"final_years_exclusive_{label}_{col}_missing_rows", n_final_missing)
    n_final_missing_any = db.execute(f"SELECT count(*) FROM c_final WHERE ({condition}) AND (number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL)").fetchone()[0]
    add(f"final_years_exclusive_{label}_either_outcome_missing_rows", n_final_missing_any)

for col in TYPE_COLS:
    for label, condition in [("SUV_only", "suv AND NOT regular_car"), ("regular_car_only", "regular_car AND NOT suv")]:
        missing = db.execute(f"SELECT count(*) FROM c_final WHERE ({condition}) AND ({col} IS NULL OR trim({col}) = '')").fetchone()[0]
        default = db.execute(f"SELECT count(*) FROM c_final WHERE ({condition}) AND upper(trim(coalesce({col}, ''))) IN ({', '.join(repr(x) for x in sorted(DEFAULTS))})").fetchone()[0]
        add(f"final_years_exclusive_{label}_{col}_missing_or_empty_rows", missing)
        add(f"final_years_exclusive_{label}_{col}_default_or_missing_rows", default)

for label, condition in [("SUV", "suv"), ("regular_car", "regular_car"), ("either_class", "suv OR regular_car")]:
    for col in VALUE_COLS:
        n_missing = db.execute(f"SELECT count(*) FROM c WHERE ({condition}) AND {col} IS NULL").fetchone()[0]
        add(f"{label}_{col}_missing_rows", n_missing)
    n_missing_any_outcome = db.execute(f"SELECT count(*) FROM c WHERE ({condition}) AND (number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL)").fetchone()[0]
    add(f"{label}_either_outcome_missing_rows", n_missing_any_outcome)
    for col in VALUE_COLS:
        n_final_missing = db.execute(f"SELECT count(*) FROM c_final WHERE ({condition}) AND {col} IS NULL").fetchone()[0]
        add(f"final_years_{label}_{col}_missing_rows", n_final_missing)
    n_final_missing_any = db.execute(f"SELECT count(*) FROM c_final WHERE ({condition}) AND (number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL)").fetchone()[0]
    add(f"final_years_{label}_either_outcome_missing_rows", n_final_missing_any)

with open(f"{OUT}/check_1.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["fact", "value"])
    w.writerows(facts)
with open(f"{OUT}/check_2.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["fact", "value"])
    w.writerows(facts)
