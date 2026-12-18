import csv
from pathlib import Path

import duckdb


DATA = Path("data/crashes.parquet")
OUT = Path("out")
YEARS = range(2013, 2026)
VALID_BOROUGHS = {"BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND"}
UNKNOWN_LABELS = {
    "UNKNOWN", "UNK", "N/A", "NA", "NAN", "NONE", "NULL", "NOT REPORTED",
    "UNSPECIFIED", "MISSING", "NOT PROVIDED",
}


def borough_kind(value):
    if value is None:
        return "missing: NULL"
    normalized = str(value).strip().upper()
    if normalized == "":
        return "missing: empty/whitespace"
    if normalized in UNKNOWN_LABELS:
        return "missing: unknown/default label"
    if normalized not in VALID_BOROUGHS:
        return "impossible/unrecognized borough value"
    return "recognized NYC borough"


def main():
    con = duckdb.connect()
    parquet = str(DATA).replace("'", "''")
    rows = con.execute(
        f"""
        SELECT CAST(crash_date AS DATE) AS crash_date, borough
        FROM read_parquet('{parquet}')
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
        """
    ).fetchall()
    # The date filter makes the in-period population explicit. The only group
    # field inspected is borough; no injury/death fields or outcomes are read.
    annual = {year: 0 for year in YEARS}
    borough_kinds = {}
    borough_values = {}
    dates = {year: [] for year in YEARS}
    for crash_date, borough in rows:
        year = crash_date.year
        annual[year] += 1
        dates[year].append(crash_date)
        kind = borough_kind(borough)
        borough_kinds[kind] = borough_kinds.get(kind, 0) + 1
        label = " ".join(str(borough).strip().split()) if borough is not None else "<NULL>"
        borough_values[label] = borough_values.get(label, 0) + 1

    # Check unassignable date values separately: a NULL date cannot be tested
    # for membership in 2013–2025 and therefore cannot enter the planned cohort.
    null_dates = con.execute(
        f"SELECT COUNT(*) FROM read_parquet('{parquet}') WHERE crash_date IS NULL"
    ).fetchone()[0]

    facts = [
        ("planned population rows with crash_date in 2013–2025", len(rows)),
        ("rows with NULL crash_date (year cannot be assigned; excluded by period filter)", null_dates),
    ]
    for year in YEARS:
        facts.append((f"planned population rows in {year}", annual[year]))
        if dates[year]:
            first, last = min(dates[year]), max(dates[year])
            partial = first.year != year or first.month != 1 or first.day != 1 or last.month != 12 or last.day != 31
            facts.append((f"{year} date coverage (first through last observed date)", f"{first} through {last}"))
            facts.append((f"{year} partial-year check", "yes" if partial else "no; full calendar-day coverage observed"))
        else:
            facts.append((f"{year} date coverage (first through last observed date)", "no crash rows"))
            facts.append((f"{year} partial-year check", "yes; no rows observed"))
    for kind in (
        "missing: NULL",
        "missing: empty/whitespace",
        "missing: unknown/default label",
        "impossible/unrecognized borough value",
        "recognized NYC borough",
    ):
        facts.append((f"borough rows: {kind}", borough_kinds.get(kind, 0)))
    facts.append(("borough rows mapped to Unknown/Other (missing or unrecognized)", sum(
        count for kind, count in borough_kinds.items() if kind != "recognized NYC borough"
    )))
    for value, count in sorted(borough_values.items(), key=lambda item: (-item[1], item[0])):
        facts.append((f"borough value count: {value}", count))

    with (OUT / "check_1.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
    with (OUT / "check_2.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)


if __name__ == "__main__":
    main()
