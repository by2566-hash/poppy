import csv
from collections import Counter
from datetime import date
from pathlib import Path

import duckdb


BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent
FIRST_YEAR = 2013
LAST_YEAR = 2025
BOROUGHS = {"BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND"}
UNKNOWN_MARKERS = {
    "UNKNOWN", "UNSPECIFIED", "NOT PROVIDED", "NOT AVAILABLE", "N/A", "NA",
    "NONE", "NULL", "OTHER", "UNASSIGNED",
}


def main():
    con = duckdb.connect()
    con.execute(f"CREATE VIEW crashes AS SELECT crash_date, borough FROM read_parquet('{DATA}')")

    all_rows = con.execute("SELECT COUNT(*) FROM crashes").fetchone()[0]
    null_dates = con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
    yearly = con.execute(
        """SELECT YEAR(crash_date) AS year, COUNT(*) AS row_count,
                  MIN(crash_date) AS first_date, MAX(crash_date) AS last_date
           FROM crashes
           WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
           GROUP BY YEAR(crash_date) ORDER BY year"""
    ).fetchall()
    plan_rows = sum(row[1] for row in yearly)

    borough_rows = con.execute(
        """SELECT borough, COUNT(*) FROM crashes
           WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
           GROUP BY borough"""
    ).fetchall()
    borough_counts = Counter()
    for value, count in borough_rows:
        if value is None:
            category = "null"
        else:
            normalized = value.strip().upper()
            if not normalized:
                category = "blank"
            elif normalized in BOROUGHS:
                category = "recognized"
            elif normalized in UNKNOWN_MARKERS:
                category = "unknown marker"
            else:
                category = "impossible/unrecognized"
        borough_counts[category] += count

    facts = [
        ("population rows, crash_date in 2013–2025 inclusive", plan_rows),
        ("all-file rows (context for crash_date filter missingness)", all_rows),
        ("all-file rows with crash_date NULL (excluded; year cannot be assigned)", null_dates),
        ("all-file rows outside 2013–2025 (excluded by period filter)", all_rows - plan_rows - null_dates),
        ("plan rows with borough NULL (retained in Unassigned/other)", borough_counts["null"]),
        ("plan rows with borough blank/whitespace (retained in Unassigned/other)", borough_counts["blank"]),
        ("plan rows with borough unknown/default marker (retained in Unassigned/other)", borough_counts["unknown marker"]),
        ("plan rows with borough impossible/unrecognized value (retained in Unassigned/other)", borough_counts["impossible/unrecognized"]),
        ("plan rows with recognized borough value", borough_counts["recognized"]),
        ("plan rows with borough NULL as share of population", f"{borough_counts['null'] / plan_rows:.6%}"),
    ]
    for year, count, first_date, last_date in yearly:
        full_start = date(year, 1, 1)
        full_end = date(year, 12, 31)
        partial = first_date > full_start or last_date < full_end
        facts.append((f"{year} population rows", count))
        facts.append((f"{year} observed date coverage", f"{first_date} through {last_date}; {'partial year' if partial else 'full calendar year'}"))

    adjacent_changes = [
        (yearly[i + 1][0], yearly[i][0], yearly[i + 1][1] - yearly[i][1])
        for i in range(len(yearly) - 1)
        if yearly[i + 1][0] == yearly[i][0] + 1
    ]
    largest_change = max(adjacent_changes, key=lambda item: abs(item[2]))
    facts.append((
        "largest absolute adjacent-year change in population row count",
        f"{largest_change[1]} to {largest_change[0]}: {largest_change[2]:+d} rows",
    ))

    for plan_id in (1, 2):
        with (OUT / f"check_{plan_id}.csv").open("w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["fact", "value"])
            writer.writerows(facts)


if __name__ == "__main__":
    main()
