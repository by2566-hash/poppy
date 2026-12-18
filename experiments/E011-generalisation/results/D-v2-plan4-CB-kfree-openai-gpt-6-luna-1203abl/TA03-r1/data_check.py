import csv
import os

import duckdb


DATA = os.path.abspath("data/crashes.parquet")
OUT = os.path.abspath("out")
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = "('' , 'unknown', 'unspecified', 'not known', 'not reported', 'n/a', 'na', 'missing', 'null')"
conn = duckdb.connect()
conn.execute("SET threads=4")
conn.execute("CREATE VIEW crashes AS SELECT crash_date, " + ", ".join(FACTORS) + f" FROM read_parquet('{DATA}')")


def write_check(option_id, facts):
    with open(os.path.join(OUT, f"check_{option_id}.csv"), "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)


# Common population check: year >= 2013 and known crash date. Factor-cell
# missingness is checked before the known-factor population filter is applied.
date_facts = conn.execute("""
    SELECT COUNT(*) FILTER (WHERE crash_date IS NULL) AS date_missing,
           MIN(crash_date) FILTER (WHERE crash_date >= DATE '2013-01-01') AS first_date,
           MAX(crash_date) FILTER (WHERE crash_date >= DATE '2013-01-01') AS last_date
    FROM crashes
""").fetchone()
factor_exprs = []
for c in FACTORS:
    factor_exprs.append(f"COUNT(*) FILTER (WHERE {c} IS NULL OR LOWER(TRIM({c})) IN {UNKNOWN}) AS {c}_missing")
    factor_exprs.append(f"COUNT(*) FILTER (WHERE LOWER(TRIM({c})) = 'unspecified') AS {c}_default_unspecified")
factor_missing = conn.execute(
    "SELECT " + ", ".join(factor_exprs) + " FROM crashes WHERE crash_date >= DATE '2013-01-01'"
).fetchone()

# A record has factor information if at least one slot contains a reported
# value other than a recognized missing/unknown sentinel.
known = " OR ".join(f"({c} IS NOT NULL AND LOWER(TRIM({c})) NOT IN {UNKNOWN})" for c in FACTORS)
year_rows = conn.execute(f"""
    SELECT YEAR(crash_date) AS year,
           COUNT(*) AS rows_in_year,
           COUNT(*) FILTER (WHERE {known}) AS rows_with_known_factor,
           MIN(crash_date) AS first_observed_date,
           MAX(crash_date) AS last_observed_date
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01'
    GROUP BY YEAR(crash_date)
    ORDER BY year
""").fetchall()

# Check missing injury values only in the option-3 target population. This
# records missingness only; it never counts/sums injury values.
speed = " OR ".join(f"LOWER(TRIM({c})) = 'unsafe speed'" for c in FACTORS)
for option_id in (1, 2, 3):
    facts = [
        ("crash_date missing rows (cannot assign to a plan year)", date_facts[0]),
        ("first observed crash_date in plan years", str(date_facts[1])),
        ("last observed crash_date in plan years", str(date_facts[2])),
    ]
    for i, c in enumerate(FACTORS):
        facts.append((f"{c}: missing/unknown/blank rows in dated plan years before factor filter", factor_missing[i * 2]))
        facts.append((f"{c}: 'Unspecified' default rows in dated plan years before factor filter", factor_missing[i * 2 + 1]))
    facts.extend([
        ("all dated rows in plan years before factor filter", sum(row[1] for row in year_rows)),
        ("plan-year rows with known factor information", sum(row[2] for row in year_rows)),
        ("plan-year rows excluded for having no known factor information", sum(row[1] - row[2] for row in year_rows)),
    ])
    if option_id == 3:
        conn.execute(
            "CREATE VIEW crashes_with_injury AS SELECT crash_date, "
            + ", ".join(FACTORS + ["number_of_persons_injured"])
            + f" FROM read_parquet('{DATA}')"
        )
        injury_missing = conn.execute(f"""
            SELECT COUNT(*) FILTER (WHERE number_of_persons_injured IS NULL)
            FROM crashes_with_injury
            WHERE crash_date >= DATE '2013-01-01' AND ({known}) AND ({speed})
        """).fetchone()[0]
        speed_population_rows = conn.execute(f"""
            SELECT COUNT(*) FROM crashes
            WHERE crash_date >= DATE '2013-01-01' AND ({known}) AND ({speed})
        """).fetchone()[0]
        speed_by_year = conn.execute(f"""
            SELECT YEAR(crash_date) AS year,
                   COUNT(*) FILTER (WHERE ({known}) AND ({speed})) AS speed_recorded_rows,
                   COUNT(*) FILTER (WHERE ({known}) AND ({speed}) AND number_of_persons_injured IS NULL) AS speed_rows_with_injury_missing
            FROM crashes_with_injury
            WHERE crash_date >= DATE '2013-01-01'
            GROUP BY YEAR(crash_date)
            ORDER BY year
        """).fetchall()
        facts.extend([
            ("speed-recorded population rows checked for injury missingness", speed_population_rows),
            ("speed-recorded population rows with number_of_persons_injured missing", injury_missing),
        ])
        for year, speed_rows, missing_injury_rows in speed_by_year:
            facts.extend([
                (f"{year}: speed-recorded population rows before injury missingness decision", speed_rows),
                (f"{year}: speed-recorded population rows with number_of_persons_injured missing", missing_injury_rows),
            ])
    for year, rows, eligible, first, last in year_rows:
        facts.extend([
            (f"{year}: all dated rows in plan years", rows),
            (f"{year}: rows with known factor information after factor filter", eligible),
            (f"{year}: first observed date", str(first)),
            (f"{year}: last observed date", str(last)),
            (f"{year}: observed range is not a complete calendar year", first.year != year or first.month != 1 or first.day != 1 or last.year != year or last.month != 12 or last.day != 31),
        ])
    write_check(option_id, facts)

print("Wrote checks for 3 plans; years=2013 onward; injury missingness was checked only for option 3")
