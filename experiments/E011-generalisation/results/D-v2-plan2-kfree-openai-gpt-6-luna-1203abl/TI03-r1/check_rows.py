import csv
from pathlib import Path

import duckdb


DATA = "data/crashes.parquet"
OUT = Path("out")
LOWER = "DATE '2013-01-01'"
UPPER = "DATE '2025-12-31'"
YEARS = range(2013, 2026)
con = duckdb.connect()
source = "read_parquet(?)"
params = [DATA]

year_rows = con.execute(
    f"""
    SELECT extract(year FROM crash_date)::INTEGER AS year,
           count(*) AS row_count,
           min(crash_date) AS first_date,
           max(crash_date) AS last_date
    FROM {source}
    WHERE crash_date BETWEEN {LOWER} AND {UPPER}
    GROUP BY year
    ORDER BY year
    """,
    params,
).fetchall()
by_year = {row[0]: row for row in year_rows}
population_count = sum(row[1] for row in year_rows)


def save_check(option_id, facts):
    with (OUT / f"check_{option_id}.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)


for option_id in (1, 2):
    facts = [
        ("population_rows_2013_2025", population_count),
        ("population_years_with_rows", len(year_rows)),
        ("population_years_requested", len(YEARS)),
        ("crash_date_missing_within_population", 0),
    ]
    for year in YEARS:
        row = by_year.get(year)
        facts.append((f"rows_{year}", row[1] if row else 0))
        facts.append(
            (
                f"observed_date_span_{year}",
                f"{row[2]} to {row[3]}" if row else "no rows",
            )
        )
        facts.append(
            (
                f"coverage_note_{year}",
                "observed dates include Jan 1 and Dec 31; reporting completeness cannot be inferred"
                if row
                else "no rows",
            )
        )

    if option_id == 2:
        borough_quality = con.execute(
            f"""
            SELECT count(*) FILTER (WHERE borough IS NULL),
                   count(*) FILTER (WHERE borough IS NOT NULL AND trim(borough) = ''),
                   count(*) FILTER (
                       WHERE upper(trim(coalesce(borough, ''))) IN
                       ('UNKNOWN', 'UNSPECIFIED', 'N/A', 'NA', 'NULL', 'NONE',
                        'NOT PROVIDED', 'NOT SPECIFIED')
                   ),
                   count(*) FILTER (
                       WHERE borough IS NOT NULL AND trim(borough) <> ''
                         AND upper(trim(borough)) NOT IN
                         ('BRONX', 'BROOKLYN', 'MANHATTAN', 'QUEENS',
                          'STATEN ISLAND', 'UNKNOWN', 'UNSPECIFIED', 'N/A',
                          'NA', 'NULL', 'NONE', 'NOT PROVIDED', 'NOT SPECIFIED')
                   )
            FROM {source}
            WHERE crash_date BETWEEN {LOWER} AND {UPPER}
            """,
            params,
        ).fetchone()
        facts.extend(
            zip(
                (
                    "borough_null_rows",
                    "borough_empty_or_whitespace_rows",
                    "borough_unknown_style_rows",
                    "borough_nonstandard_label_rows",
                ),
                borough_quality,
            )
        )
        facts.append(("borough_missing_share", borough_quality[0] / population_count))
        facts.append(("borough_missing_or_blank_share", (borough_quality[0] + borough_quality[1]) / population_count))
        labels = con.execute(
            f"""
            SELECT coalesce(nullif(trim(borough), ''), '[missing/blank]') AS label,
                   count(*)
            FROM {source}
            WHERE crash_date BETWEEN {LOWER} AND {UPPER}
            GROUP BY label
            ORDER BY label
            """,
            params,
        ).fetchall()
        facts.extend((f"borough_label_rows_{label}", count) for label, count in labels)

    save_check(option_id, facts)

print(f"Wrote checks for {population_count} dated crash rows across {len(year_rows)} years.")
