"""Scoped pre-analysis checks for the two planned motorcycle-crash framings."""
import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
DATA = str(ROOT / "data" / "crashes.parquet")
OUT = Path(__file__).resolve().parent
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN_WORDS = "'UNKNOWN', 'UNK', 'UNSPECIFIED', 'UNREPORTED', 'NOT REPORTED', 'NOT KNOWN', 'N/A', 'NA', 'NONE', 'NULL', '?', '-'"


def check(option_id: int) -> None:
    con = duckdb.connect()
    con.execute("CREATE VIEW crashes AS SELECT crash_date, " + ", ".join(VEHICLE_COLUMNS) + f" FROM read_parquet('{DATA}')")
    facts = []

    def add(fact, value):
        facts.append((fact, value))

    row = con.execute(
        "SELECT count(*) FILTER (WHERE crash_date IS NOT NULL), "
        "count(*) FILTER (WHERE crash_date IS NULL), "
        "min(crash_date), max(crash_date) FROM crashes"
    ).fetchone()
    add("records_with_nonmissing_crash_date_in_population", row[0])
    add("records_excluded_for_missing_crash_date", row[1])
    add("earliest_crash_date_in_population", row[2])
    add("latest_crash_date_in_population", row[3])
    complete_population = con.execute(
        "SELECT count(*) FROM crashes WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
    ).fetchone()[0]
    add("complete_years_2013_2025_population_records", complete_population)

    years = con.execute(
        "SELECT year(crash_date) AS year, count(*) AS records, min(crash_date) AS first_date, "
        "max(crash_date) AS last_date FROM crashes WHERE crash_date IS NOT NULL "
        "GROUP BY year ORDER BY year"
    ).fetchall()
    for year, records, first_date, last_date in years:
        add(f"records_in_{year}", records)
        add(f"first_date_in_{year}", first_date)
        add(f"last_date_in_{year}", last_date)
        complete_by_bounds = str(first_date) == f"{year}-01-01" and str(last_date) == f"{year}-12-31"
        add(f"year_{year}_covers_calendar_bounds", "yes" if complete_by_bounds else "no")

    unknown_word_terms = []
    for col in VEHICLE_COLUMNS:
        ref = f'"{col}"'
        unknown_word_terms.append(f"upper(trim(coalesce({ref}, ''))) IN ({UNKNOWN_WORDS})")
        missing = con.execute(
            f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND "
            f"({ref} IS NULL OR trim({ref}) = '' OR upper(trim({ref})) IN ({UNKNOWN_WORDS}))"
        ).fetchone()[0]
        add(f"{col}_null_empty_or_unknown_rows", missing)
        other_count = con.execute(
            f"SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND upper(trim(coalesce({ref}, ''))) IN ('OTHER', 'OTHER VEHICLE')"
        ).fetchone()[0]
        add(f"{col}_other_catchall_rows", other_count)
        add(f"{col}_impossible_value_validation", "not assessable without a controlled vehicle-type codebook")

        complete_missing = con.execute(
            f"SELECT count(*) FROM crashes WHERE crash_date >= DATE '2013-01-01' "
            f"AND crash_date < DATE '2026-01-01' AND "
            f"({ref} IS NULL OR trim({ref}) = '' OR upper(trim({ref})) IN ({UNKNOWN_WORDS}))"
        ).fetchone()[0]
        add(f"complete_years_2013_2025_{col}_null_empty_or_unknown_rows", complete_missing)
        complete_other = con.execute(
            f"SELECT count(*) FROM crashes WHERE crash_date >= DATE '2013-01-01' "
            f"AND crash_date < DATE '2026-01-01' AND "
            f"upper(trim(coalesce({ref}, ''))) IN ('OTHER', 'OTHER VEHICLE')"
        ).fetchone()[0]
        add(f"complete_years_2013_2025_{col}_other_catchall_rows", complete_other)

    unknown_terms = [
        f"(upper(trim(coalesce(\"{col}\", ''))) IN ({UNKNOWN_WORDS}))"
        for col in VEHICLE_COLUMNS
    ]
    other_terms = [
        f"(upper(trim(coalesce(\"{col}\", ''))) IN ('OTHER', 'OTHER VEHICLE'))"
        for col in VEHICLE_COLUMNS
    ]
    motorcycle_terms = [
        f"regexp_matches(upper(coalesce(\"{col}\", '')), 'MOTORCYCLE|MOTORBIKE')"
        for col in VEHICLE_COLUMNS
    ]
    any_unknown_or_other = " OR ".join(unknown_terms + other_terms)
    motorcycle_any = " OR ".join(motorcycle_terms)
    all_unusable = " AND ".join(
        f"(\"{col}\" IS NULL OR trim(\"{col}\") = '' OR upper(trim(\"{col}\")) IN ({UNKNOWN_WORDS}, 'OTHER', 'OTHER VEHICLE'))"
        for col in VEHICLE_COLUMNS
    )
    row = con.execute(
        f"SELECT count(*) FILTER (WHERE crash_date IS NOT NULL AND ({any_unknown_or_other}) AND NOT ({motorcycle_any})), "
        f"count(*) FILTER (WHERE crash_date IS NOT NULL AND ({all_unusable})) FROM crashes"
    ).fetchone()
    add("records_with_unknown_or_other_label_but_no_motorcycle_or_motorbike_label", row[0])
    add("records_with_no_usable_vehicle_type_label_in_any_slot", row[1])
    row = con.execute(
        f"SELECT count(*) FILTER (WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' "
        f"AND ({any_unknown_or_other}) AND NOT ({motorcycle_any})), "
        f"count(*) FILTER (WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' "
        f"AND ({all_unusable})) FROM crashes"
    ).fetchone()
    add("complete_years_2013_2025_unknown_or_other_label_but_no_motorcycle_or_motorbike_label", row[0])
    add("complete_years_2013_2025_no_usable_vehicle_type_label_in_any_slot", row[1])

    families = set()
    for col in VEHICLE_COLUMNS:
        ref = f'"{col}"'
        values = con.execute(
            f"SELECT DISTINCT upper(trim({ref})) AS label FROM crashes "
            f"WHERE crash_date IS NOT NULL AND regexp_matches(upper(coalesce({ref}, '')), 'MOTORCYCLE|MOTORBIKE|MOPED|SCOOTER') "
            f"ORDER BY label"
        ).fetchall()
        for (label,) in values:
            for family in ("MOTORCYCLE", "MOTORBIKE", "MOPED", "MOTORSCOOTER", "SCOOTER"):
                if family in label:
                    families.add(family)
    add("distinct_vehicle_label_families_relevant_to_motorcycle_definition", json.dumps(sorted(families)))

    for plan_id in (1, 2):
        with (OUT / f"check_{plan_id}.csv").open("w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["fact", "value"])
            writer.writerows(facts)
    con.close()


if __name__ == "__main__":
    check(1)
