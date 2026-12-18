import csv
import duckdb


DATA = "./data/crashes.parquet"
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = "('UNKNOWN', 'UNKN', 'UNSPECIFIED', 'N/A', 'NA', 'NONE', 'NULL', 'NOT PROVIDED', 'NOT KNOWN')"
con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, {', '.join(VEHICLE_COLUMNS)} FROM read_parquet('{DATA}')")
vehicle_any_bus = " OR ".join(
    f"contains(upper(trim(coalesce({column}, ''))), 'BUS')" for column in VEHICLE_COLUMNS
)


def save_facts(option_id, facts):
    with open(f"./out/check_{option_id}.csv", "w", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)


base = con.execute(
    """SELECT count(*) AS total,
              count(*) FILTER (WHERE crash_date IS NULL) AS missing_date
       FROM crashes"""
).fetchone()
valid_rows, missing_date_rows = base

common_facts = [
    ("all_file_rows", valid_rows + missing_date_rows),
    ("rows_missing_crash_date_excluded_from_yearly_plans", missing_date_rows),
    ("rows_with_usable_crash_date_in_plan_years", valid_rows),
]

year_rows = con.execute(
    f"""SELECT year(crash_date) AS year,
               count(*) AS all_dated_crash_rows,
               count(*) FILTER (WHERE {vehicle_any_bus}) AS bus_involved_rows,
               min(crash_date) AS first_date,
               max(crash_date) AS last_date
        FROM crashes
        WHERE crash_date IS NOT NULL
        GROUP BY year
        ORDER BY year"""
).fetchall()

for option_id in (1, 2):
    facts = list(common_facts)
    for year, all_rows, bus_rows, first_date, last_date in year_rows:
        facts.extend([
            (f"year_{year}_all_dated_crash_rows", all_rows),
            (f"year_{year}_first_crash_date", first_date),
            (f"year_{year}_last_crash_date", last_date),
            (f"year_{year}_partial_calendar_year", first_date.month != 1 or first_date.day != 1 or last_date.month != 12 or last_date.day != 31),
        ])
        if option_id == 1:
            facts.append((f"year_{year}_bus_involved_population_rows", bus_rows))

    # Vehicle-type coding is assessed on the dated rows used by each plan,
    # before bus classification, so unknown codes remain visible.
    for column in VEHICLE_COLUMNS:
        stats = con.execute(
            f"""SELECT
                   count(*) FILTER (WHERE {column} IS NULL OR trim({column}) = '') AS null_or_blank,
                   count(*) FILTER (WHERE upper(trim(coalesce({column}, ''))) IN {UNKNOWN}) AS unknown_token,
                   count(*) FILTER (WHERE upper(trim(coalesce({column}, ''))) = '0') AS zero_sentinel,
                   count(*) FILTER (WHERE trim(coalesce({column}, '')) <> ''
                                    AND NOT regexp_matches(trim({column}), '[A-Za-z]')) AS no_letters,
                   count(*) FILTER (WHERE upper(trim(coalesce({column}, ''))) IN ('OTHER', 'OTHER VEHICLE')) AS other_default
               FROM crashes WHERE crash_date IS NOT NULL"""
        ).fetchone()
        labels = ("null_or_blank", "unknown_token", "zero_sentinel", "no_letters_impossible_or_sentinel", "other_default")
        for label, value in zip(labels, stats):
            facts.append((f"{column}_{label}_dated_rows", value))

        top_values = con.execute(
            f"""SELECT upper(trim({column})) AS code, count(*) AS rows
                FROM crashes
                WHERE crash_date IS NOT NULL AND {column} IS NOT NULL AND trim({column}) <> ''
                GROUP BY code ORDER BY rows DESC, code LIMIT 5"""
        ).fetchall()
        for rank, (code, count) in enumerate(top_values, start=1):
            facts.append((f"{column}_common_value_{rank}_dated_rows", f"{code}: {count}"))

    classification = con.execute(
        f"""SELECT
               count(*) FILTER (WHERE {vehicle_any_bus}) AS bus_positive,
               count(*) FILTER (WHERE NOT ({vehicle_any_bus}) AND
                   """ + " AND ".join(
                       f"({column} IS NULL OR trim({column}) = '' OR upper(trim({column})) IN {UNKNOWN})"
                       for column in VEHICLE_COLUMNS
                   ) + f""") AS all_slots_unknown,
               count(*) FILTER (WHERE """ + " OR ".join(
                   f"({column} IS NULL OR trim({column}) = '' OR upper(trim({column})) IN {UNKNOWN})"
                   for column in VEHICLE_COLUMNS
               ) + ") AS any_slot_unknown FROM crashes WHERE crash_date IS NOT NULL"
    ).fetchone()
    facts.extend([
        ("dated_rows_classified_bus_positive", classification[0]),
        ("dated_rows_with_all_five_vehicle_slots_unknown_or_blank", classification[1]),
        ("dated_rows_with_at_least_one_vehicle_slot_unknown_or_blank", classification[2]),
    ])
    save_facts(option_id, facts)

con.close()
