import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
con = duckdb.connect()
data_path = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, borough, on_street_name, number_of_persons_injured, number_of_persons_killed FROM read_parquet('{data_path}')")

coverage = con.execute("""
    SELECT EXTRACT(year FROM crash_date)::INTEGER AS year,
           min(crash_date)::VARCHAR AS first_date,
           max(crash_date)::VARCHAR AS last_date,
           count(*) FILTER (WHERE crash_date IS NOT NULL) AS dated_rows,
           count(*) AS rows_in_year,
           count(*) FILTER (WHERE lower(trim(coalesce(borough, ''))) = 'manhattan') AS manhattan_rows,
           count(*) FILTER (
             WHERE lower(trim(coalesce(borough, ''))) = 'manhattan'
               AND lower(trim(coalesce(on_street_name, ''))) NOT IN
                   ('', 'unknown', 'unspecified', 'not known', 'n/a', 'na', 'none', 'null', '0', 'other')
           ) AS manhattan_named_street_rows
    FROM crashes
    WHERE crash_date IS NOT NULL
    GROUP BY 1 ORDER BY 1
""").fetchall()
null_dates = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
full_years = [row[0] for row in coverage if row[1] == f"{row[0]}-01-01" and row[2] == f"{row[0]}-12-31"]
year_start = f"{min(full_years)}-01-01"
year_end = f"{max(full_years) + 1}-01-01"

borough_checks = con.execute("""
    SELECT count(*) FILTER (WHERE borough IS NULL OR lower(trim(borough)) IN ('', 'unknown', 'unspecified', 'not known', 'n/a', 'na', 'none', 'null', '0')) AS missing_or_default,
           count(*) FILTER (WHERE borough IS NOT NULL AND lower(trim(borough)) NOT IN
             ('', 'unknown', 'unspecified', 'not known', 'n/a', 'na', 'none', 'null', '0', 'manhattan', 'bronx', 'brooklyn', 'queens', 'staten island')) AS unexpected,
           count(*) FILTER (WHERE lower(trim(coalesce(borough, ''))) IN ('bronx', 'brooklyn', 'queens', 'staten island')) AS valid_other_borough,
           count(*) FILTER (WHERE lower(trim(coalesce(borough, ''))) = 'manhattan') AS manhattan
    FROM crashes WHERE crash_date >= ? AND crash_date < ?
""", [year_start, year_end]).fetchone()

for option_id, injury_column in [(1, None), (2, "number_of_persons_injured"), (3, "number_of_persons_killed")]:
    facts = []
    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    add("Date-filter rows with missing crash_date (not assigned to a year)", null_dates)
    add("Final full years selected after coverage check", f"{min(full_years)}-{max(full_years)}")
    add("Final plan years: dated rows across all boroughs", sum(row[4] for row in coverage if row[0] in full_years))
    for year, first_date, last_date, dated_rows, all_rows, manhattan_rows, named_rows in coverage:
        add(f"Year {year}: first date", first_date)
        add(f"Year {year}: last date", last_date)
        add(f"Year {year}: rows with a date", dated_rows)
        add(f"Year {year}: rows in the year", all_rows)
        add(f"Year {year}: Manhattan rows before street-name filter", manhattan_rows)
        add(f"Year {year}: Manhattan rows with usable street name", named_rows)

    selected_counts = [(row[0], row[6]) for row in coverage if row[0] in full_years]
    for year, row_count in selected_counts:
        add(f"Final population: Manhattan rows with usable street name in {year}", row_count)
    adjacent_changes = [(abs(selected_counts[i][1] - selected_counts[i - 1][1]), selected_counts[i - 1][0], selected_counts[i][0], selected_counts[i - 1][1], selected_counts[i][1]) for i in range(1, len(selected_counts))]
    largest_change = max(adjacent_changes)
    add("Largest adjacent-year absolute change in usable-street Manhattan rows", f"{largest_change[0]} rows, {largest_change[1]} to {largest_change[2]} ({largest_change[3]} to {largest_change[4]})")

    add("Borough filter, final plan years: missing/blank/unknown/default rows", borough_checks[0])
    add("Borough filter, final plan years: unexpected borough labels", borough_checks[1])
    add("Borough filter, final plan years: valid other-borough rows excluded", borough_checks[2])
    add("Final plan years: Manhattan rows before street-name filter", borough_checks[3])
    add("Borough filter, final plan years: missing/blank/unknown/default share of all rows", f"{borough_checks[0] / sum(row[4] for row in coverage if row[0] in full_years):.6%}")

    manhattan_street = con.execute("""
        SELECT count(*) AS n,
               count(*) FILTER (WHERE on_street_name IS NULL OR lower(trim(on_street_name)) IN
                 ('', 'unknown', 'unspecified', 'not known', 'n/a', 'na', 'none', 'null', '0', 'other')) AS unusable
        FROM crashes WHERE lower(trim(coalesce(borough, ''))) = 'manhattan'
          AND crash_date >= ? AND crash_date < ?
    """, [year_start, year_end]).fetchone()
    add("Street grouping, final plan years: Manhattan population rows", manhattan_street[0])
    add("Street grouping, final plan years: missing/blank/unknown/default labels", manhattan_street[1])
    add("Street grouping, final plan years: missing/blank/unknown/default share of Manhattan rows", f"{manhattan_street[1] / manhattan_street[0]:.6%}")
    label_forms = con.execute("""
        WITH usable AS (
          SELECT on_street_name, upper(trim(on_street_name)) AS normalized
          FROM crashes
          WHERE lower(trim(coalesce(borough, ''))) = 'manhattan'
            AND crash_date >= ? AND crash_date < ?
            AND lower(trim(coalesce(on_street_name, ''))) NOT IN
              ('', 'unknown', 'unspecified', 'not known', 'n/a', 'na', 'none', 'null', '0', 'other')
        ), variant_groups AS (
          SELECT normalized, count(*) AS rows
          FROM usable GROUP BY normalized HAVING count(DISTINCT on_street_name) > 1
        )
        SELECT (SELECT count(*) FROM usable WHERE on_street_name <> normalized),
               (SELECT count(DISTINCT on_street_name) FROM usable),
               (SELECT count(DISTINCT normalized) FROM usable),
               (SELECT count(*) FROM variant_groups),
               (SELECT coalesce(sum(rows), 0) FROM variant_groups)
    """, [year_start, year_end]).fetchone()
    add("Street grouping, final plan years: rows with whitespace/case altered by trim+uppercase normalization", label_forms[0])
    add("Street grouping, final plan years: distinct usable raw labels", label_forms[1])
    add("Street grouping, final plan years: distinct usable labels after trim+uppercase normalization", label_forms[2])
    add("Street grouping, final plan years: normalized groups combining multiple raw forms", label_forms[3])
    add("Street grouping, final plan years: rows in normalized groups with multiple raw forms", label_forms[4])

    if injury_column:
        n_missing = con.execute(f"""
            SELECT count(*) FROM crashes
            WHERE lower(trim(coalesce(borough, ''))) = 'manhattan'
              AND crash_date >= ? AND crash_date < ?
              AND lower(trim(coalesce(on_street_name, ''))) NOT IN
                  ('', 'unknown', 'unspecified', 'not known', 'n/a', 'na', 'none', 'null', '0', 'other')
              AND {injury_column} IS NULL
        """, [year_start, year_end]).fetchone()[0]
        add(f"{injury_column}: missing values among Manhattan rows with usable street names", n_missing)
        add(f"{injury_column}: missing share among Manhattan rows with usable street names", f"{n_missing / (manhattan_street[0] - manhattan_street[1]):.6%}")
    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(facts)

print(json.dumps({"year_coverage": coverage, "selected_full_years": full_years, "missing_dates": null_dates, "borough_checks": borough_checks}, default=str, indent=2))
