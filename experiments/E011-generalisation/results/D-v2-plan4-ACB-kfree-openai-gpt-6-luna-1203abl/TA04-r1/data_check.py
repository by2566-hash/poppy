import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = ("", "unknown", "unspecified", "not known", "not reported", "n/a", "na", "none")
VALID_FACTORS = (
    "accelerator defective", "aggressive driving/road rage", "alcohol involvement", "animals action",
    "backing unsafely", "brakes defective", "cell phone (hand-held)", "cell phone (hands-free)",
    "driver inattention/distraction", "driver inexperience", "driverless/runaway vehicle", "drugs (illegal)",
    "eating or drinking", "failure to keep right", "failure to yield right-of-way", "fatigued/drowsy",
    "fell asleep", "following too closely", "glare", "headlights defective", "illness",
    "lane marking improper/inadequate", "listening/using headphones", "lost consciousness", "obstruction/debris",
    "other electronic device", "other lighting defects", "other vehicular", "outside car distraction",
    "oversized vehicle", "passenger distraction", "passing too closely", "passing or lane usage improper",
    "pavement defective", "pavement slippery", "pedestrian/bicyclist/other pedestrian error/confusion",
    "physical disability", "prescription medication", "reaction to other uninvolved vehicle",
    "reaction to uninvolved vehicle", "shoulders defective/improper", "steering failure", "texting",
    "tinted windows", "tire failure/inadequate", "tow hitch defective", "traffic control device improper/non-working",
    "traffic control disregarded", "turning improperly", "unsafe lane changing", "unsafe speed", "unspecified",
    "using on board navigation device", "vehicle vandalism", "view obstructed/limited", "windshield inadequate",
)
VALID_SQL = "(" + ", ".join(repr(value) for value in VALID_FACTORS) + ")"

con = duckdb.connect()
con.execute("CREATE VIEW crashes AS SELECT crash_date, " + ", ".join(FACTORS) + f" FROM read_parquet('{ROOT / 'data/crashes.parquet'}')")

years = con.execute("""
    SELECT EXTRACT(year FROM crash_date)::INTEGER AS year,
           COUNT(*)::BIGINT AS rows,
           MIN(crash_date)::VARCHAR AS first_date,
           MAX(crash_date)::VARCHAR AS last_date
    FROM crashes
    WHERE crash_date IS NOT NULL
    GROUP BY 1 ORDER BY 1
""").fetchall()
full_years = [year for year, _, first_date, last_date in years
              if first_date == f"{year}-01-01" and last_date == f"{year}-12-31"]
full_year_filter = "(" + ", ".join(str(year) for year in full_years) + ")"

for option_id in (1, 2, 3):
    facts = []

    def add(fact, value):
        facts.append((fact, str(value)))

    add("population_rows_all_years", sum(row[1] for row in years))
    add("population_rows_final_complete_years", sum(row[1] for row in years if row[0] in full_years))
    add("final_plan_complete_years", ",".join(map(str, full_years)))
    add("crash_date_missing_rows_excluded_from_year_grouping", con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0])
    add("number_of_calendar_years_with_crash_dates", len(years))
    known_by_year = {}
    known_condition = " OR ".join(
        f"LOWER(TRIM(COALESCE(\"{column}\", ''))) IN {VALID_SQL} AND LOWER(TRIM(COALESCE(\"{column}\", ''))) != 'unspecified'"
        for column in FACTORS
    )
    known_total = con.execute(f"""
        SELECT COUNT(*) FILTER (WHERE {known_condition})::BIGINT,
               COUNT(*) FILTER (WHERE NOT ({known_condition}))::BIGINT
        FROM crashes WHERE EXTRACT(year FROM crash_date) IN {full_year_filter}
    """).fetchone()
    add("rows_with_at_least_one_known_factor_final_years", known_total[0])
    add("rows_with_no_known_factor_final_years", known_total[1])
    for year, rows, first_date, last_date in years:
        add(f"rows_{year}", rows)
        add(f"first_crash_date_{year}", first_date)
        add(f"last_crash_date_{year}", last_date)
        # Boundary completeness is assessed against the calendar-year boundaries.
        add(f"coverage_{year}", "full" if first_date == f"{year}-01-01" and last_date == f"{year}-12-31" else "partial")
        if year in full_years:
            known_rows = con.execute(f"""
                SELECT COUNT(*) FILTER (WHERE {known_condition})::BIGINT,
                       COUNT(*) FILTER (WHERE NOT ({known_condition}))::BIGINT
                FROM crashes WHERE EXTRACT(year FROM crash_date) = {year}
            """).fetchone()
            add(f"rows_with_at_least_one_known_factor_{year}", known_rows[0])
            add(f"rows_with_no_known_factor_{year}", known_rows[1])
            known_by_year[year] = known_rows[0]

    total_by_year = {year: rows for year, rows, _, _ in years if year in full_years}
    total_changes = [(year - 1, year, total_by_year[year] - total_by_year[year - 1]) for year in full_years if year - 1 in total_by_year]
    largest_total_change = max(total_changes, key=lambda item: abs(item[2]))
    known_changes = [(year - 1, year, known_by_year[year] - known_by_year[year - 1]) for year in full_years if year - 1 in known_by_year]
    largest_known_change = max(known_changes, key=lambda item: abs(item[2]))
    add("largest_adjacent_change_all_crash_rows_years", f"{largest_total_change[0]}-{largest_total_change[1]}")
    add("largest_adjacent_change_all_crash_rows_before_after_delta", f"{total_by_year[largest_total_change[0]]},{total_by_year[largest_total_change[1]]},{largest_total_change[2]}")
    add("largest_adjacent_change_known_factor_rows_years", f"{largest_known_change[0]}-{largest_known_change[1]}")
    add("largest_adjacent_change_known_factor_rows_before_after_delta", f"{known_by_year[largest_known_change[0]]},{known_by_year[largest_known_change[1]]},{largest_known_change[2]}")

    for column in FACTORS:
        quoted = '"' + column + '"'
        counts = con.execute(f"""
            SELECT COUNT(*)::BIGINT,
                   COUNT(*) FILTER (WHERE {quoted} IS NULL)::BIGINT,
                   COUNT(*) FILTER (WHERE LOWER(TRIM(COALESCE({quoted}, ''))) IN {UNKNOWN})::BIGINT,
                   COUNT(*) FILTER (WHERE LOWER(TRIM(COALESCE({quoted}, ''))) = 'unspecified')::BIGINT,
                   COUNT(*) FILTER (WHERE LOWER(TRIM(COALESCE({quoted}, ''))) NOT IN {VALID_SQL} AND LOWER(TRIM(COALESCE({quoted}, ''))) NOT IN {UNKNOWN})::BIGINT,
                   COUNT(DISTINCT NULLIF(TRIM({quoted}), ''))::BIGINT
            FROM crashes WHERE EXTRACT(year FROM crash_date) IN {full_year_filter}
        """).fetchone()
        add(f"{column}_rows_checked", counts[0])
        add(f"{column}_null_rows", counts[1])
        add(f"{column}_missing_or_unknown_rows", counts[2])
        add(f"{column}_unspecified_default_rows", counts[3])
        add(f"{column}_impossible_or_unrecognized_rows", counts[4])
        add(f"{column}_distinct_nonempty_labels", counts[5])
        labels = con.execute(f"""
            SELECT DISTINCT COALESCE(NULLIF(TRIM({quoted}), ''), '<NULL/blank>') AS label
            FROM crashes WHERE EXTRACT(year FROM crash_date) IN {full_year_filter} ORDER BY 1
        """).fetchall()
        invalid_labels = [label for (label,) in labels if label != "<NULL/blank>" and label.lower() not in VALID_FACTORS]
        add(f"{column}_unrecognized_labels_for_validity_review", json.dumps(invalid_labels, ensure_ascii=False))
        for year, _, _, _ in years:
            if year in full_years:
                year_counts = con.execute(f"""
                    SELECT COUNT(*) FILTER (WHERE {quoted} IS NULL)::BIGINT,
                           COUNT(*) FILTER (WHERE LOWER(TRIM(COALESCE({quoted}, ''))) IN {UNKNOWN})::BIGINT,
                           COUNT(*) FILTER (WHERE LOWER(TRIM(COALESCE({quoted}, ''))) = 'unspecified')::BIGINT,
                           COUNT(*) FILTER (WHERE LOWER(TRIM(COALESCE({quoted}, ''))) NOT IN {VALID_SQL} AND LOWER(TRIM(COALESCE({quoted}, ''))) NOT IN {UNKNOWN})::BIGINT
                    FROM crashes WHERE EXTRACT(year FROM crash_date) = {year}
                """).fetchone()
                add(f"{column}_null_rows_{year}", year_counts[0])
                add(f"{column}_missing_or_unknown_rows_{year}", year_counts[1])
                add(f"{column}_unspecified_default_rows_{year}", year_counts[2])
                add(f"{column}_impossible_or_unrecognized_rows_{year}", year_counts[3])

    with (OUT / f"check_{option_id}.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
