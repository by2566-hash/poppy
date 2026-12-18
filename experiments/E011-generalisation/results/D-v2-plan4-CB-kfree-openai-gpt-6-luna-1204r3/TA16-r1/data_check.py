import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = {"UNSPECIFIED", "UNKNOWN", "UNK", "N/A", "NA", "NOT KNOWN", "NOT REPORTED", "NOT AVAILABLE", "NULL"}
PLAN_YEARS = (2013, 2025)
EXPECTED = {
    "ACCELERATOR DEFECTIVE", "ALCOHOL INVOLVEMENT", "ANIMALS ACTION", "BACKING UNSAFELY",
    "BRAKES DEFECTIVE", "CELL PHONE (HAND-HELD)", "CELL PHONE (HANDS-FREE)",
    "DRIVER INATTENTION/DISTRACTION", "DRIVER INEXPERIENCE", "DRIVERLESS/RUNAWAY VEHICLE",
    "DRUGS (ILLEGAL)", "FAILURE TO KEEP RIGHT", "FAILURE TO YIELD RIGHT-OF-WAY", "FATIGUED/DROWSY",
    "FELL ASLEEP", "FOLLOWING TOO CLOSELY", "GLARE", "ILLNESS", "LANE MARKING IMPROPER/INADEQUATE",
    "LOST CONSCIOUSNESS", "OTHER ELECTRONIC DEVICE", "OTHER LIGHTING DEFECTS", "OTHER VEHICULAR",
    "OUTSIDE CAR DISTRACTION", "PASSENGER DISTRACTION", "PAVEMENT DEFECTIVE", "PAVEMENT SLIPPERY",
    "PEDESTRIAN/BICYCLIST/OTHER PEDESTRIAN ERROR/CONFUSION", "PHYSICAL DISABILITY",
    "PRESCRIPTION MEDICATION", "REACTION TO OTHER UNINVOLVED VEHICLE", "STEERING FAILURE",
    "TIRE FAILURE/INADEQUATE", "TRAFFIC CONTROL DEVICE IMPROPER/NON-WORKING",
    "TRAFFIC CONTROL DISREGARDED", "TURNING IMPROPERLY", "UNSAFE LANE CHANGING", "UNSAFE SPEED",
    "VIEW OBSTRUCTED/LIMITED", "OTHER", "DRIVER DISTRACTION", "PASSING OR LANE USAGE IMPROPER",
    "PAVEMENT WET", "TRAFFIC CONTROL DEVICE DISREGARDED", "UNSAFE BACKING",
}


def sql_ident(name):
    return '"' + name.replace('"', '""') + '"'


def main():
    con = duckdb.connect()
    path = str(DATA).replace("'", "''")
    cols = ", ".join(["crash_date"] + [sql_ident(c) for c in FACTORS])
    con.execute(f"CREATE VIEW crashes AS SELECT {cols} FROM read_parquet('{path}')")
    rows = []

    def add(fact, value):
        rows.append({"fact": fact, "value": str(value)})

    coverage = con.execute(
        "SELECT MIN(crash_date), MAX(crash_date), COUNT(*) FILTER (WHERE crash_date IS NULL), COUNT(*) "
        "FROM crashes"
    ).fetchone()
    min_date, max_date, no_date, file_rows = coverage
    add("file_rows_total (crash_date only; context)", file_rows)
    add("rows with missing crash_date (cannot be assigned to a calendar-year group)", no_date)
    add("minimum crash_date", min_date)
    add("maximum crash_date", max_date)
    years = con.execute(
        "SELECT YEAR(crash_date) AS year, COUNT(*) AS rows, MIN(crash_date) AS first_date, "
        "MAX(crash_date) AS last_date FROM crashes WHERE crash_date IS NOT NULL "
        "GROUP BY YEAR(crash_date) ORDER BY year"
    ).fetchall()
    for year, count, first, last in years:
        add(f"rows in year {year}", count)
        add(f"first crash_date in year {year}", first)
        add(f"last crash_date in year {year}", last)
        add(f"year {year} coverage", "partial" if first != pd.Timestamp(year=int(year), month=1, day=1).date() or last != pd.Timestamp(year=int(year), month=12, day=31).date() else "full calendar year")
    planned_counts = [(int(year), int(count)) for year, count, _, _ in years if PLAN_YEARS[0] <= int(year) <= PLAN_YEARS[1]]
    adjacent = [(abs(b[1] - a[1]), a[0], b[0], b[1] - a[1]) for a, b in zip(planned_counts, planned_counts[1:])]
    largest_change = max(adjacent)
    add(f"largest absolute change in annual crash-row denominator among neighboring planned years {PLAN_YEARS[0]}-{PLAN_YEARS[1]}",
        f"{largest_change[1]} to {largest_change[2]}: {largest_change[3]:+d} rows (absolute change {largest_change[0]})")

    # Check the five planned factor fields on all dated rows, before applying
    # the exact alcohol-label numerator rule.
    for col in FACTORS:
        ident = sql_ident(col)
        stats = con.execute(
            f"SELECT COUNT(*) FILTER (WHERE {ident} IS NULL OR TRIM({ident}) = '') AS blank_or_null, "
            f"COUNT(*) FILTER (WHERE UPPER(TRIM({ident})) IN ({','.join(repr(x) for x in sorted(UNKNOWN))})) AS unknown, "
            f"COUNT(*) FILTER (WHERE UPPER(TRIM({ident})) = 'UNSPECIFIED') AS unspecified, "
            f"COUNT(*) FILTER (WHERE REGEXP_MATCHES(TRIM({ident}), '^[0-9]+$')) AS numeric_labels, "
            f"COUNT(*) FILTER (WHERE {ident} IS NOT NULL AND TRIM({ident}) <> '' "
            f"AND UPPER(TRIM({ident})) NOT IN ({','.join(repr(x) for x in sorted(EXPECTED | UNKNOWN))})) AS unexpected "
            f"FROM crashes WHERE crash_date IS NOT NULL AND YEAR(crash_date) BETWEEN {PLAN_YEARS[0]} AND {PLAN_YEARS[1]}"
        ).fetchone()
        add(f"{col}: null or empty rows among planned years (checked before alcohol filter)", stats[0])
        add(f"{col}: unknown-like rows among planned years (checked before alcohol filter)", stats[1])
        add(f"{col}: 'Unspecified' default rows among planned years (checked before alcohol filter)", stats[2])
        add(f"{col}: numeric-only labels (potentially impossible category values) among planned years", stats[3])
        add(f"{col}: nonempty labels outside the reference category list among planned years (checked before alcohol filter)", stats[4])
        examples = con.execute(
            f"SELECT UPPER(TRIM({ident})) AS label, COUNT(*) AS n FROM crashes "
            f"WHERE crash_date IS NOT NULL AND YEAR(crash_date) BETWEEN {PLAN_YEARS[0]} AND {PLAN_YEARS[1]} "
            f"AND {ident} IS NOT NULL AND TRIM({ident}) <> '' "
            f"AND UPPER(TRIM({ident})) NOT IN ({','.join(repr(x) for x in sorted(EXPECTED | UNKNOWN))}) "
            f"GROUP BY 1 ORDER BY n DESC, label LIMIT 20"
        ).fetchall()
        add(f"{col}: examples of nonempty labels outside reference category list in planned years", json.dumps(examples))

    pd.DataFrame(rows, columns=["fact", "value"]).to_csv(OUT / "check_1.csv", index=False)
    pd.DataFrame(rows, columns=["fact", "value"]).to_csv(OUT / "check_2.csv", index=False)
    print(f"Wrote scoped checks: {len(rows)} facts per file; date span {min_date} to {max_date}")


if __name__ == "__main__":
    main()
