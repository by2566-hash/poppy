import calendar
import csv
import re
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = {"unknown", "not known", "not reported", "n/a", "na", "none", "null", "missing"}
DEFAULT = {"unspecified"}


def main():
    con = duckdb.connect()
    con.execute("SET TimeZone='UTC'")
    con.execute("CREATE VIEW crashes AS SELECT crash_date, " + ", ".join(FACTORS) + f" FROM read_parquet('{DATA.as_posix()}')")
    years = con.execute("""
        SELECT YEAR(crash_date) AS year, COUNT(*) AS rows,
               MIN(crash_date) AS first_date, MAX(crash_date) AS last_date,
               COUNT(DISTINCT crash_date) AS observed_days
        FROM crashes WHERE crash_date >= DATE '2013-01-01'
        GROUP BY year ORDER BY year
    """).fetchall()
    total = con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date >= DATE '2013-01-01'").fetchone()[0]
    facts = [
        ("rows in planned population (crash_date year >= 2013)", total),
        ("rows with missing crash_date (unassignable to a planned year)", con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]),
    ]
    for year, rows, first_date, last_date, observed_days in years:
        expected_days = 366 if calendar.isleap(year) else 365
        facts.extend([
            (f"{year} rows", rows),
            (f"{year} first observed crash_date", first_date),
            (f"{year} last observed crash_date", last_date),
            (f"{year} distinct crash dates observed (of {expected_days} calendar days)", observed_days),
            (f"{year} partial-year boundary coverage", "yes" if first_date.year > year or first_date.month > 1 or first_date.day > 1 or last_date.month < 12 or last_date.day < 31 else "no"),
        ])

    # Check each factor field across all rows in the planned years, before applying
    # the Unsafe Speed classification. Counts are row-level for that field.
    for col in FACTORS:
        vals = con.execute(f"""
            SELECT LOWER(TRIM(COALESCE({col}, ''))) AS v, COUNT(*) AS n
            FROM crashes
            WHERE crash_date >= DATE '2013-01-01'
            GROUP BY v
        """).fetchall()
        missing_n = sum(n for v, n in vals if v == "" or v in UNKNOWN)
        default_n = sum(n for v, n in vals if v in DEFAULT)
        # In this free-text-coded field, numeric-only labels cannot name a
        # contributing factor. Preserve unfamiliar textual labels as possible
        # legacy categories rather than misclassifying them as impossible.
        invalid = [(v, n) for v, n in vals if re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)", v)]
        invalid_n = sum(n for _, n in invalid)
        facts.extend([
            (f"{col}: rows missing/unknown (NULL, blank, or unknown token)", missing_n),
            (f"{col}: rows at default value Unspecified", default_n),
            (f"{col}: rows with numeric-only impossible factor label", invalid_n),
            (f"{col}: numeric-only impossible label examples", "; ".join(f"{v} ({n})" for v, n in invalid) or "none"),
        ])
    no_factor_expr = " AND ".join(
        f"(LOWER(TRIM(COALESCE({col}, ''))) IN ('', 'unspecified', 'unknown', 'not known', 'not reported', 'n/a', 'na', 'none', 'null', 'missing') OR REGEXP_MATCHES(LOWER(TRIM(COALESCE({col}, ''))), '^[+-]?([0-9]+([.][0-9]*)?|[.][0-9]+)$'))"
        for col in FACTORS
    )
    no_factor = con.execute(f"SELECT COUNT(*) FROM crashes WHERE crash_date >= DATE '2013-01-01' AND ({no_factor_expr})").fetchone()[0]
    facts.append(("rows with no usable factor label in any of the five fields (missing/unknown/Unspecified/numeric-only)", no_factor))
    facts.append(("rows in usable-factor population (at least one non-missing, non-unknown, non-Unspecified, non-numeric-only factor label)", total - no_factor))
    complete_total = con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'").fetchone()[0]
    complete_no_factor = con.execute(f"SELECT COUNT(*) FROM crashes WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' AND ({no_factor_expr})").fetchone()[0]
    facts.extend([
        ("complete plan years 2013-2025 total crash rows", complete_total),
        ("complete plan years 2013-2025 rows with no usable factor in any field", complete_no_factor),
        ("complete plan years 2013-2025 rows with at least one usable factor field", complete_total - complete_no_factor),
    ])
    for col in FACTORS:
        vals_complete = con.execute(f"""
            SELECT LOWER(TRIM(COALESCE({col}, ''))) AS v, COUNT(*) AS n
            FROM crashes WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
            GROUP BY v
        """).fetchall()
        missing_complete = sum(n for v, n in vals_complete if v == "" or v in UNKNOWN)
        default_complete = sum(n for v, n in vals_complete if v in DEFAULT)
        numeric_complete = sum(n for v, n in vals_complete if re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)", v))
        facts.extend([
            (f"2013-2025 {col}: missing/unknown rows", missing_complete),
            (f"2013-2025 {col}: Unspecified rows", default_complete),
            (f"2013-2025 {col}: numeric-only impossible labels", numeric_complete),
        ])
    usable_year_counts = []
    for year, *_ in years:
        no_factor_year = con.execute(
            f"SELECT COUNT(*) FROM crashes WHERE YEAR(crash_date) = ? AND ({no_factor_expr})", [year]
        ).fetchone()[0]
        facts.append((f"{year} rows with no usable factor label in any of the five fields", no_factor_year))
        year_total = next(row[1] for row in years if row[0] == year)
        usable_year_count = year_total - no_factor_year
        usable_year_counts.append((year, usable_year_count))
        facts.append((f"{year} rows in usable-factor population", usable_year_count))
        for col in FACTORS:
            field_stats = con.execute(f"""
                SELECT COUNT(*) FILTER (WHERE LOWER(TRIM(COALESCE({col}, ''))) IN
                    ('', 'unknown', 'not known', 'not reported', 'n/a', 'na', 'none', 'null', 'missing')),
                       COUNT(*) FILTER (WHERE LOWER(TRIM(COALESCE({col}, ''))) = 'unspecified')
                FROM crashes WHERE YEAR(crash_date) = ?
            """, [year]).fetchone()
            facts.extend([
                (f"{year} {col}: missing/unknown rows", field_stats[0]),
                (f"{year} {col}: Unspecified rows", field_stats[1]),
            ])
    complete_usable_counts = [(y, n) for y, n in usable_year_counts if y <= 2025]
    usable_changes = [
        (complete_usable_counts[i - 1][0], complete_usable_counts[i][0], complete_usable_counts[i][1] - complete_usable_counts[i - 1][1])
        for i in range(1, len(complete_usable_counts))
    ]
    if usable_changes:
        left, right, change = max(usable_changes, key=lambda item: abs(item[2]))
        facts.extend([
            ("largest absolute neighboring-year change in usable-factor denominator, complete years 2013-2025", abs(change)),
            ("years of largest neighboring-year usable-factor denominator change, complete years 2013-2025", f"{left} to {right}"),
            ("signed neighboring-year usable-factor denominator change, complete years 2013-2025", change),
        ])
    # Largest adjacent-year change in the row-count denominator/population.
    changes = [(years[i - 1][0], years[i][0], years[i][1] - years[i - 1][1]) for i in range(1, len(years))]
    if changes:
        left, right, change = max(changes, key=lambda x: abs(x[2]))
        facts.extend([
            ("largest absolute neighboring-year population row change", abs(change)),
            ("years of largest neighboring-year population row change", f"{left} to {right}"),
            ("signed neighboring-year population row change", change),
        ])

    # Same scope/checks for each framing; these are data quality/coverage facts,
    # not outcome calculations.
    for option_id in (1, 2, 3):
        with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["fact", "value"])
            writer.writerows(facts)
    con.close()


if __name__ == "__main__":
    main()
