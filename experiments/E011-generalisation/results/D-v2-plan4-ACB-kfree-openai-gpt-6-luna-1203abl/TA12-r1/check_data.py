import csv
import datetime
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = str(ROOT / "data" / "crashes.parquet")
TODAY = datetime.date.today().isoformat()
SENTINELS = "DATE '1900-01-01', DATE '1970-01-01', DATE '2000-01-01'"
VALID_DATE = (
    "crash_date IS NOT NULL "
    "AND crash_date >= DATE '1900-01-01' "
    f"AND crash_date <= DATE '{TODAY}' "
    f"AND crash_date NOT IN ({SENTINELS})"
)

con = duckdb.connect()
plans = {
    1: ["number_of_persons_injured", "number_of_persons_killed"],
    2: ["number_of_persons_injured", "number_of_persons_killed"],
    3: ["number_of_persons_killed"],
}

# Date checks happen before applying the date filter so excluded date rows are visible.
date_check = con.execute(
    f"""
    SELECT
      count(*) FILTER (WHERE crash_date IS NULL),
      count(*) FILTER (
        WHERE crash_date < DATE '1900-01-01' OR crash_date > DATE '{TODAY}'
      ),
      count(*) FILTER (WHERE crash_date IN ({SENTINELS})),
      min(crash_date), max(crash_date)
    FROM read_parquet('{PARQUET}')
    """
).fetchone()

year_coverage = con.execute(
    f"""
    SELECT year(crash_date), min(crash_date), max(crash_date), count(*)
    FROM read_parquet('{PARQUET}')
    WHERE {VALID_DATE}
    GROUP BY 1 ORDER BY 1
    """
).fetchall()

for framing_id, outcomes in plans.items():
    missing_select = ", ".join(
        f"count(*) FILTER (WHERE {column} IS NULL) AS missing_{i}"
        for i, column in enumerate(outcomes)
    )
    by_year = con.execute(
        f"""
        SELECT year(crash_date), count(*) AS candidate_rows, {missing_select}
        FROM read_parquet('{PARQUET}')
        WHERE {VALID_DATE}
        GROUP BY 1 ORDER BY 1
        """
    ).fetchall()
    overall = con.execute(
        f"""
        SELECT count(*), {missing_select}
        FROM read_parquet('{PARQUET}')
        WHERE {VALID_DATE}
        """
    ).fetchone()
    complete = " AND ".join(f"{column} IS NOT NULL" for column in outcomes)
    eligible_by_year = con.execute(
        f"""
        SELECT year(crash_date), count(*)
        FROM read_parquet('{PARQUET}')
        WHERE {VALID_DATE} AND {complete}
        GROUP BY 1 ORDER BY 1
        """
    ).fetchall()
    eligible_total = con.execute(
        f"SELECT count(*) FROM read_parquet('{PARQUET}') "
        f"WHERE {VALID_DATE} AND {complete}"
    ).fetchone()[0]

    facts = [
        ("Rows with valid usable crash_date (candidate rows)", overall[0]),
        ("Rows eligible after plan outcome-completeness filter", eligible_total),
        ("Rows with NULL crash_date before date filtering", date_check[0]),
        ("Rows with impossible/out-of-range crash_date before date filtering", date_check[1]),
        (
            "Rows at default/sentinel crash_date values (1900-01-01, 1970-01-01, 2000-01-01)",
            date_check[2],
        ),
        ("Earliest/latest stored crash_date", f"{date_check[3]} / {date_check[4]}"),
    ]
    for year, first_date, last_date, count in year_coverage:
        year_end = datetime.date(year, 12, 31)
        facts.append(
            (
                f"Year {year}: candidate rows; date coverage {first_date} to {last_date}; "
                f"partial_year={first_date != datetime.date(year, 1, 1) or last_date != year_end}",
                count,
            )
        )
    for i, column in enumerate(outcomes):
        facts.append(
            (f"Rows with NULL {column} among valid-date candidate rows", overall[i + 1])
        )
    for row in by_year:
        year, count, *missing = row
        facts.append((f"Year {year}: candidate rows before outcome-completeness filter", count))
        for i, column in enumerate(outcomes):
            facts.append((f"Year {year}: rows with NULL {column}", missing[i]))
    for year, count in eligible_by_year:
        facts.append((f"Year {year}: eligible rows after outcome-completeness filter", count))

    full_years = range(2013, 2026)
    candidate_by_year = {row[0]: row[1] for row in by_year}
    eligible_lookup = dict(eligible_by_year)
    full_year_candidate_rows = sum(candidate_by_year.get(year, 0) for year in full_years)
    full_year_eligible_rows = sum(eligible_lookup.get(year, 0) for year in full_years)
    facts.extend(
        [
            ("2013-2025 candidate rows before outcome-completeness filter", full_year_candidate_rows),
            ("2013-2025 rows missing at least one required outcome field", full_year_candidate_rows - full_year_eligible_rows),
            ("2013-2025 eligible rows after outcome-completeness filter", full_year_eligible_rows),
        ]
    )
    final_eligible = [
        (year, eligible_lookup[year])
        for year in full_years
        if year in eligible_lookup
    ]
    adjacent_changes = [
        (abs(later_count - earlier_count), earlier_year, later_year, later_count - earlier_count)
        for (earlier_year, earlier_count), (later_year, later_count)
        in zip(final_eligible, final_eligible[1:])
    ]
    _, earlier_year, later_year, change = max(adjacent_changes)
    facts.append(
        (
            f"Largest absolute adjacent-year eligible-row change in 2013-2025: "
            f"{earlier_year} to {later_year} (signed change)",
            change,
        )
    )
    for i, column in enumerate(outcomes):
        full_year_missing = sum(
            row[i + 2]
            for row in by_year
            if 2013 <= row[0] <= 2025
        )
        facts.append((f"2013-2025 rows with NULL {column}", full_year_missing))

    with (OUT / f"check_{framing_id}.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
    print(f"Framing {framing_id}: {eligible_total} eligible rows; {eligible_by_year}")
