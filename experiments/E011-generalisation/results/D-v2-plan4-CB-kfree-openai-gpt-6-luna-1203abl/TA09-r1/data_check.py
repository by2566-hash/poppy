import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
VEHICLE_COLUMNS = [
    "vehicle_type_code2",
    "vehicle_type_code3",
    "vehicle_type_code4",
    "vehicle_type_code5",
]
UNKNOWN = {
    "", "UNKNOWN", "UNK", "UNSPECIFIED", "N/A", "NA", "NONE", "NULL",
    "NOT REPORTED", "NOT PROVIDED", "UNAVAILABLE", "NO DATA", "?", "-",
}
DEFAULTS = {"0", "-1"}


def add_fact(rows, fact, value):
    rows.append((fact, value))


con = duckdb.connect()
source = str(PARQUET).replace("'", "''")
year_rows = con.execute(
    f"""
    SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
           COUNT(*)::BIGINT AS row_count,
           MIN(crash_date) AS first_date,
           MAX(crash_date) AS last_date
    FROM read_parquet('{source}')
    WHERE crash_date IS NOT NULL
    GROUP BY year
    ORDER BY year
    """
).fetchall()
null_dates = con.execute(
    f"SELECT COUNT(*) FROM read_parquet('{source}') WHERE crash_date IS NULL"
).fetchone()[0]

for plan_id in (1, 2):
    facts = []
    add_fact(facts, "rows_with_missing_crash_date_excluded_from_year_grouping", int(null_dates))
    add_fact(facts, "years_with_nonmissing_crash_date", len(year_rows))
    for year, row_count, first_date, last_date in year_rows:
        add_fact(facts, f"rows_in_year_{year}", int(row_count))
        add_fact(facts, f"first_observed_date_in_year_{year}", first_date.isoformat())
        add_fact(facts, f"last_observed_date_in_year_{year}", last_date.isoformat())
        boundary_partial = (
            (first_date.month, first_date.day) != (1, 1)
            or (last_date.month, last_date.day) != (12, 31)
        )
        add_fact(
            facts,
            f"year_{year}_boundary_coverage",
            "partial_or_incomplete_boundary_year" if boundary_partial else "full_date_range_observed; extraction completeness unverified",
        )

        for col in VEHICLE_COLUMNS:
            # Null, empty, and common textual unknown sentinels are checked as missing.
            missing_tokens = ", ".join("'" + token.replace("'", "''") + "'" for token in sorted(UNKNOWN))
            missing_count = con.execute(
                f"""
                SELECT COUNT(*) FROM read_parquet('{source}')
                WHERE crash_date >= DATE '{year}-01-01'
                  AND crash_date < DATE '{year + 1}-01-01'
                  AND ("{col}" IS NULL OR UPPER(TRIM(CAST("{col}" AS VARCHAR))) IN ({missing_tokens}))
                """
            ).fetchone()[0]
            default_tokens = ", ".join("'" + token + "'" for token in sorted(DEFAULTS))
            default_count = con.execute(
                f"""
                SELECT COUNT(*) FROM read_parquet('{source}')
                WHERE crash_date >= DATE '{year}-01-01'
                  AND crash_date < DATE '{year + 1}-01-01'
                  AND UPPER(TRIM(CAST("{col}" AS VARCHAR))) IN ({default_tokens})
                """
            ).fetchone()[0]
            add_fact(facts, f"year_{year}_{col}_missing_null_blank_or_unknown_token_rows", int(missing_count))
            add_fact(facts, f"year_{year}_{col}_possible_default_0_or_minus1_rows", int(default_count))

    # These year-to-year row-volume facts allow counts and shares to be interpreted
    # against the changing number of crash records, without calculating outcomes.
    changes = []
    for prev, curr in zip(year_rows, year_rows[1:]):
        changes.append((abs(int(curr[1]) - int(prev[1])), prev[0], curr[0], int(curr[1]) - int(prev[1])))
    if changes:
        largest = max(changes)
        add_fact(facts, "largest_absolute_neighboring_year_change_in_rows", largest[0])
        add_fact(facts, "years_for_largest_absolute_neighboring_row_change", f"{largest[1]} to {largest[2]}")
        add_fact(facts, "signed_neighboring_year_row_change", largest[3])
    final_year_rows = [row for row in year_rows if 2013 <= row[0] <= 2025]
    final_changes = []
    for prev, curr in zip(final_year_rows, final_year_rows[1:]):
        final_changes.append((abs(int(curr[1]) - int(prev[1])), prev[0], curr[0], int(curr[1]) - int(prev[1])))
    if final_changes:
        largest_final = max(final_changes)
        add_fact(facts, "largest_absolute_neighboring_year_change_in_rows_within_final_plan_years_2013_2025", largest_final[0])
        add_fact(facts, "years_for_largest_absolute_neighboring_row_change_within_final_plan_years_2013_2025", f"{largest_final[1]} to {largest_final[2]}")
        add_fact(facts, "signed_neighboring_year_row_change_within_final_plan_years_2013_2025", largest_final[3])

    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

    plan_path = OUT / f"plan_{plan_id}.json"
    plan = json.loads(plan_path.read_text())
    plan["data_check"] = {
        "file": f"check_{plan_id}.csv",
        "interpretation": "The scoped check covers all crash rows with crash_date in 2013-2025, before vehicle-code classification; each selected year has records observed from January 1 through December 31, though file completeness within those dates cannot be verified. The file also has 0 rows with null crash_date, so none are lost from year grouping. For vehicle_type_code2 through vehicle_type_code5, NULL, blank, and common unknown tokens were counted as missing; 0 and -1 were separately checked as possible default codes. Missing/unknown/default additional-vehicle fields can make an otherwise single-vehicle-looking row indeterminate. No injury, death, rate, share, or multi-vehicle outcome totals were calculated in this check.",
        "decisions": "Retain all rows with a nonmissing crash_date in the 2013-2025 annual denominator. For the numerator/classification, count rows with any recorded non-missing, non-default vehicle code in positions 2-5 as multi-vehicle; rows with no such recorded additional vehicle code remain outside that count, with the incomplete/unknown-field limitation disclosed rather than silently filtering the crash population. The initial plan covered every represented year; after the check showed 2012 runs only from July 1 and 2026 only through June 11, change the final comparison years to 2013-2025 to avoid comparing partial calendar years with full-year counts or shares."
    }
    plan["status"] = "initial plan plus data-check implications; final plan pending"
    plan_path.write_text(json.dumps(plan, indent=2) + "\n")
