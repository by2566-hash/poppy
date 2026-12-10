import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
TARGET = "Driver Inattention/Distraction"
UNKNOWN = {"", "unknown", "unspecified", "not known", "not reported", "n/a", "na", "none", "null"}

con = duckdb.connect()
selected_columns = ["crash_date", *FACTORS]
projection = ", ".join(f'"{col}"' for col in selected_columns)
con.execute(
    f"CREATE VIEW crashes AS SELECT {projection} FROM read_parquet('{PARQUET.as_posix()}')"
)

# Inspect the contributing-factor vocabulary solely to identify missing/default
# and impossible factor values for the planned classification.
distinct = {}
for col in FACTORS:
    distinct[col] = con.execute(
        f'SELECT DISTINCT "{col}" FROM crashes WHERE crash_date IS NOT NULL'
    ).fetchall()
valid_factors = {
    "Animal Action", "Backing Unsafely", "Driver Inattention/Distraction",
    "Driver Inexperience", "Driverless/Runaway Vehicle", "Failure to Keep Right",
    "Failure to Yield Right-of-Way", "Fatigued/Drowsy", "Following Too Closely",
    "Glare", "Lost Consciousness", "Obstruction/Debris", "Other Vehicular",
    "Outside Car Distraction", "Pavement Defective", "Passing or Lane Usage Improper",
    "Passenger Distraction", "Pedestrian/Bicyclist/Other Pedestrian Error/Confusion",
    "Physical Disability", "Prescription Medication", "Reaction to Other Uninvolved Vehicle",
    "Steering Failure", "Texting", "Traffic Control Disregarded", "Turning Improperly",
    "Unsafe Lane Changing", "Unsafe Speed", "View Obstructed/Limited", "Alcohol Involvement",
    "Brakes Defective", "Cell Phone (hand-held)", "Cell Phone (hands-free)", "Drugs (illegal)",
    "Eating or Drinking", "Other Electronic Device", "Other Lighting Defects",
    "Tire Failure/Inadequate", "Tow Hitch Defective", "Unspecified", "Vehicle Vandalism",
    "Windshield Inadequate", "Other", "Other*", "Other Vehicular*",
}

for plan_id in (1, 2, 3):
    # The plan is loaded after the initial plans have been written; year scope is
    # all years available in crash_date. No outcome values are read here.
    plan = json.loads((OUT / f"plan_{plan_id}.json").read_text())
    rows = []

    def fact(name, value):
        rows.append({"fact": name, "value": str(value)})

    years = con.execute(
        "SELECT year(crash_date) AS yr, count(*) AS n, min(crash_date) AS first_date, "
        "max(crash_date) AS last_date FROM crashes WHERE crash_date IS NOT NULL "
        "GROUP BY yr ORDER BY yr"
    ).fetchall()
    if plan_id == 3:
        con.execute(
            "CREATE OR REPLACE TEMP VIEW crashes_with_injury AS SELECT "
            f"{projection}, number_of_persons_injured FROM read_parquet('{PARQUET.as_posix()}')"
        )
    year_nums = [r[0] for r in years]
    fact("year_range_in_file", f"{year_nums[0]}-{year_nums[-1]}")
    for yr, n, first_date, last_date in years:
        fact(f"year_{yr}_all_crash_rows", n)
        fact(f"year_{yr}_date_coverage", f"{first_date} through {last_date}")
        if plan_id in (1, 2):
            fact(f"year_{yr}_plan_population_rows", n)

        for col in FACTORS:
            qcol = f'"{col}"'
            # NULL, blank, and common textual unknowns are missing. Values
            # outside the known NYC factor vocabulary are counted separately.
            missing, unknown, invalid, numeric_only, exact = con.execute(
                f"SELECT "
                f"count(*) FILTER (WHERE {qcol} IS NULL OR lower(trim({qcol})) IN (" 
                f"'','unknown','unspecified','not known','not reported','n/a','na','none','null')), "
                f"count(*) FILTER (WHERE {qcol} IS NOT NULL AND lower(trim({qcol})) IN (" 
                f"'unknown','unspecified','not known','not reported','n/a','na','none','null')), "
                f"count(*) FILTER (WHERE {qcol} IS NOT NULL AND trim({qcol}) <> '' "
                f"AND trim({qcol}) NOT IN ({','.join(repr(x) for x in sorted(valid_factors))})), "
                f"count(*) FILTER (WHERE {qcol} IS NOT NULL AND regexp_matches(trim({qcol}), '^[0-9]+$')), "
                f"count(*) FILTER (WHERE {qcol} = ?) FROM crashes "
                f"WHERE crash_date IS NOT NULL AND year(crash_date) = ?",
                [TARGET, yr],
            ).fetchone()
            fact(f"year_{yr}_{col}_missing_null_blank_unknown", missing)
            fact(f"year_{yr}_{col}_missing_share", f"{missing / n:.6f}")
            fact(f"year_{yr}_{col}_unknown_tokens_included_above", unknown)
            fact(f"year_{yr}_{col}_outside_known_vocabulary", invalid)
            fact(f"year_{yr}_{col}_numeric_only_possible_invalid_values", numeric_only)
            fact(f"year_{yr}_{col}_target_label_rows", exact)
            # Preserve the observed vocabulary for interpretation of the
            # vocabulary check; this is a data-quality check, not an outcome.
            values = con.execute(
                f"SELECT coalesce(nullif(trim({qcol}), ''), '<NULL/blank>') AS v, count(*) "
                f"FROM crashes WHERE crash_date IS NOT NULL AND year(crash_date) = ? "
                f"GROUP BY v ORDER BY count(*) DESC, v",
                [yr],
            ).fetchall()
            fact(f"year_{yr}_{col}_observed_values", json.dumps(values, ensure_ascii=False))

        selected_expr = " OR ".join(f'"{c}" = ?' for c in FACTORS)
        if plan_id == 3:
            pop_n, outcome_missing = con.execute(
                f"SELECT count(*) FILTER (WHERE ({selected_expr})), "
                f"count(*) FILTER (WHERE ({selected_expr}) AND number_of_persons_injured IS NULL) "
                "FROM crashes_with_injury WHERE crash_date IS NOT NULL AND year(crash_date) = ?",
                [TARGET] * 10 + [yr],
            ).fetchone()
            fact(f"year_{yr}_plan_population_distraction_crashes", pop_n)
            fact(f"year_{yr}_number_of_persons_injured_missing_in_distraction_population", outcome_missing)
        else:
            fact(f"year_{yr}_distraction_recorded_crashes_any_factor_field", con.execute(
                f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND year(crash_date) = ? "
                f"AND ({selected_expr})", [yr] + [TARGET] * 5
            ).fetchone()[0])

    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(rows)

con.close()
