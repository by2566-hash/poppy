from pathlib import Path

import duckdb
import pandas as pd


DATA = Path(__file__).resolve().parents[1] / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent / "check_1.csv"

con = duckdb.connect()
con.execute("SET threads=4")
data_path = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, vehicle_type_code1 FROM read_parquet('{data_path}')")

rows = con.execute("""
    SELECT year(crash_date)::INTEGER AS year,
           count(*)::BIGINT AS rows,
           min(crash_date) AS first_date,
           max(crash_date) AS last_date,
           count(*) FILTER (WHERE vehicle_type_code1 IS NULL)::BIGINT AS code_null,
           count(*) FILTER (
               WHERE vehicle_type_code1 IS NOT NULL
                 AND trim(vehicle_type_code1) = ''
           )::BIGINT AS code_blank_after_trim,
           count(*) FILTER (
               WHERE vehicle_type_code1 IS NOT NULL
                 AND lower(trim(vehicle_type_code1)) IN
                     ('unknown', 'unspecified', 'unreported', 'not known',
                      'not stated', 'n/a', 'na', 'none', 'null', '?')
           )::BIGINT AS code_unknown_marker,
           count(*) FILTER (
               WHERE vehicle_type_code1 IS NOT NULL
                 AND trim(vehicle_type_code1) <> ''
                 AND lower(trim(vehicle_type_code1)) NOT IN
                     ('unknown', 'unspecified', 'unreported', 'not known',
                      'not stated', 'n/a', 'na', 'none', 'null', '?')
           )::BIGINT AS code_other_nonblank,
           count(*) FILTER (
               WHERE vehicle_type_code1 IS NULL
                  OR trim(vehicle_type_code1) = ''
                  OR lower(trim(vehicle_type_code1)) IN
                     ('unknown', 'unspecified', 'unreported', 'not known',
                      'not stated', 'n/a', 'na', 'none', 'null', '?')
           )::BIGINT AS code_missing_broad
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY 1 ORDER BY 1
""").df()

top_value = con.execute("""
    SELECT vehicle_type_code1, count(*)::BIGINT AS n
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
      AND vehicle_type_code1 IS NOT NULL
      AND trim(vehicle_type_code1) <> ''
    GROUP BY vehicle_type_code1
    ORDER BY n DESC, vehicle_type_code1
    LIMIT 1
""").fetchone()
date_null = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]

facts = []
facts.append(("rows_in_population_2013_2025", int(rows["rows"].sum())))
facts.append(("crash_date_NULL_rows_in_source_before_year_filter", int(date_null)))
facts.append(("vehicle_type_code1_NULL_rows_2013_2025", int(rows["code_null"].sum())))
facts.append(("vehicle_type_code1_trimmed_blank_rows_2013_2025", int(rows["code_blank_after_trim"].sum())))
facts.append(("vehicle_type_code1_unknown_marker_rows_2013_2025", int(rows["code_unknown_marker"].sum())))
facts.append(("vehicle_type_code1_broad_missing_rows_2013_2025", int(rows["code_missing_broad"].sum())))
for row in rows.itertuples(index=False):
    year = int(row.year)
    facts.extend([
        (f"rows_{year}", int(row.rows)),
        (f"coverage_{year}", f"{row.first_date} through {row.last_date}"),
        (f"vehicle_type_code1_NULL_rows_{year}", int(row.code_null)),
        (f"vehicle_type_code1_trimmed_blank_rows_{year}", int(row.code_blank_after_trim)),
        (f"vehicle_type_code1_unknown_marker_rows_{year}", int(row.code_unknown_marker)),
        (f"vehicle_type_code1_broad_missing_rows_{year}", int(row.code_missing_broad)),
    ])
facts.extend([
    ("vehicle_type_code1_top_nonblank_literal_in_2013_2025", str(top_value[0])),
    ("vehicle_type_code1_top_nonblank_literal_rows_in_2013_2025", int(top_value[1])),
    ("vehicle_type_code1_impossible_values_assessable_from_schema", "no: no valid vehicle-code vocabulary supplied"),
])
pd.DataFrame(facts, columns=["fact", "value"]).to_csv(OUT, index=False)
print(f"Wrote {OUT}")
print(rows.to_string(index=False))
print(f"Most frequent nonblank literal: {top_value}")
