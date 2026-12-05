import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
OUT.mkdir(exist_ok=True)

outcomes_by_option = {
    1: ["number_of_motorist_injured", "number_of_motorist_killed"],
    2: ["number_of_motorist_injured", "number_of_motorist_killed"],
    3: ["number_of_motorist_killed"],
}

for option_id, outcome_columns in outcomes_by_option.items():
    con = duckdb.connect()
    parquet_path = str(DATA).replace("'", "''")
    selected_columns = ", ".join(["crash_date", "borough", *outcome_columns])
    con.execute(f"CREATE VIEW crashes AS SELECT {selected_columns} FROM read_parquet('{parquet_path}')")
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    add("rows with null crash_date (year cannot be assigned)", con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0])
    year_rows = con.execute("""
        SELECT year(crash_date) AS yr, count(*) AS n,
               min(crash_date) AS first_date, max(crash_date) AS last_date,
               count(*) FILTER (WHERE (borough IS NULL OR trim(borough) = '' OR lower(trim(borough)) IN ('unknown', 'unspecified', 'unk', 'n/a', 'na', 'none', 'null')))
                   AS borough_missing_unknown,
               count(*) FILTER (WHERE borough IS NOT NULL AND trim(borough) <> ''
                                AND lower(trim(borough)) NOT IN ('bronx', 'brooklyn', 'manhattan', 'queens', 'staten island', 'unknown', 'unspecified', 'unk', 'n/a', 'na', 'none', 'null'))
                   AS borough_unexpected
        FROM crashes WHERE crash_date IS NOT NULL GROUP BY yr ORDER BY yr
    """).fetchall()
    if year_rows:
        add("calendar years represented in crash_date", ", ".join(str(r[0]) for r in year_rows))
        for yr, n, first_date, last_date, missing_borough, unexpected_borough in year_rows:
            add(f"year {yr}: all dated crash rows", n)
            add(f"year {yr}: borough missing/blank/unknown before borough filter", missing_borough)
            add(f"year {yr}: borough unexpected value before borough filter", unexpected_borough)
            if first_date.month != 1 or first_date.day != 1 or last_date.month != 12 or last_date.day != 31:
                add(f"year {yr}: partial-year coverage (first date; last date)", f"yes; {first_date}; {last_date}")
            else:
                add(f"year {yr}: partial-year coverage (first date; last date)", f"no; {first_date}; {last_date}")

        full_years = [r for r in year_rows if r[2].month == 1 and r[2].day == 1 and r[3].month == 12 and r[3].day == 31]
        if full_years:
            start_year, end_year = full_years[0][0], full_years[-1][0]
            total_rows = sum(r[1] for r in full_years)
            missing_borough = sum(r[4] for r in full_years)
            unexpected_borough = sum(r[5] for r in full_years)
            add(f"full calendar years {start_year}-{end_year}: all dated crash rows", total_rows)
            add(f"full calendar years {start_year}-{end_year}: borough missing/blank/unknown before borough filter", missing_borough)
            add(f"full calendar years {start_year}-{end_year}: borough missing/blank/unknown share of dated rows", f"{missing_borough / total_rows:.6%}")
            add(f"full calendar years {start_year}-{end_year}: borough unexpected value before borough filter", unexpected_borough)

    # The population before completeness filtering is the requested two boroughs.
    borough_match = "lower(trim(borough)) IN ('bronx', 'manhattan')"
    complete_outcomes = " AND ".join(f"{col} IS NOT NULL" for col in outcome_columns)
    for yr, *_ in year_rows:
        missing_selects = ", ".join(f"count(*) FILTER (WHERE {col} IS NULL)" for col in outcome_columns)
        row = con.execute(f"""
            SELECT count(*),
                   count(*) FILTER (WHERE {complete_outcomes}),
                   {missing_selects},
                   count(*) FILTER (WHERE lower(trim(borough)) = 'bronx'),
                   count(*) FILTER (WHERE lower(trim(borough)) = 'manhattan')
            FROM crashes
            WHERE crash_date IS NOT NULL AND year(crash_date) = {int(yr)} AND {borough_match}
        """).fetchone()
        candidate_n, eligible_n = row[:2]
        missing_counts = row[2:2 + len(outcome_columns)]
        bx_n, mn_n = row[-2:]
        add(f"year {yr}: Bronx or Manhattan candidate crashes before outcome completeness filter", candidate_n)
        add(f"year {yr}: Bronx candidate crashes before outcome completeness filter", bx_n)
        add(f"year {yr}: Manhattan candidate crashes before outcome completeness filter", mn_n)
        add(f"year {yr}: eligible crashes with all required motorist outcomes nonmissing", eligible_n)
        for col, missing_count in zip(outcome_columns, missing_counts):
            add(f"year {yr}: candidate crashes missing {col}", missing_count)
        # Grouping borough is checked within the geographic population; exact normalized group labels are retained.
        group_missing = con.execute(f"""
            SELECT count(*) FROM crashes WHERE crash_date IS NOT NULL AND year(crash_date) = {int(yr)}
              AND {borough_match} AND (borough IS NULL OR trim(borough) = '')
        """).fetchone()[0]
        add(f"year {yr}: selected-population rows missing borough group", group_missing)

    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(facts)
    con.close()
