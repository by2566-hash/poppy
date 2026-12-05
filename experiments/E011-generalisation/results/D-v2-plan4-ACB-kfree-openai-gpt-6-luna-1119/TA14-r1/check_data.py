import csv
import datetime as dt
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
PARQUET = ROOT / "data" / "crashes.parquet"
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = {
    "unknown", "unspecified", "not stated", "not reported", "not known",
    "n/a", "na", "none", "null", "missing", "",
}
UNKNOWN_CODE_TERMS = sorted(UNKNOWN - {""})
UNKNOWN_SQL = ",".join(repr(x) for x in UNKNOWN_CODE_TERMS)


def query(con, sql):
    return con.execute(sql).fetchall()


con = duckdb.connect()
con.execute("SET threads=2")
selected_columns = ["crash_date", "number_of_persons_killed", *TYPE_COLUMNS]
con.execute(
    f"CREATE VIEW crashes AS SELECT {', '.join(selected_columns)} FROM read_parquet('{PARQUET.as_posix()}')"
)
date_rows = query(
    con,
    """SELECT year(crash_date) AS yr, min(crash_date), max(crash_date), count(*)
       FROM crashes WHERE crash_date IS NOT NULL GROUP BY yr ORDER BY yr""",
)
date_nulls = query(con, "SELECT count(*) FROM crashes WHERE crash_date IS NULL")[0][0]
year_info = {}
for yr, first, last, n in date_rows:
    full_start = dt.date(int(yr), 1, 1)
    full_end = dt.date(int(yr), 12, 31)
    year_info[int(yr)] = {
        "first": first,
        "last": last,
        "partial": first > full_start or last < full_end,
        "rows": int(n),
    }

all_years = sorted(year_info)
plans = {
    1: {"type_scope": "year"},
    2: {"type_scope": "population"},
}

for pid, config in plans.items():
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    add("file_years_with_nonnull_crash_date", ", ".join(map(str, all_years)))
    add("null_crash_date_rows_filewide", date_nulls)
    for yr in all_years:
        info = year_info[yr]
        add(f"year_{yr}_date_coverage", f"{info['first']} through {info['last']}; {'partial' if info['partial'] else 'full'} by observed endpoints")
        if pid == 1:
            pop_rows = info["rows"]
        else:
            pop_rows = query(
                con,
                f"SELECT count(*) FROM crashes WHERE year(crash_date)={yr} AND number_of_persons_killed >= 1",
            )[0][0]
        add(f"year_{yr}_rows_in_plan_population", pop_rows)

        # Filter columns are checked among the year's rows before the fatality filter.
        missing_killed = query(
            con,
            f"SELECT count(*) FROM crashes WHERE year(crash_date)={yr} AND number_of_persons_killed IS NULL",
        )[0][0]
        negative_killed = query(
            con,
            f"SELECT count(*) FROM crashes WHERE year(crash_date)={yr} AND number_of_persons_killed < 0",
        )[0][0]
        add(f"year_{yr}_number_of_persons_killed_missing_rows_before_filter", missing_killed)
        add(f"year_{yr}_number_of_persons_killed_impossible_negative_rows_before_filter", negative_killed)

        scope = f"year(crash_date)={yr}"
        if pid == 2:
            scope += " AND number_of_persons_killed >= 1"
        view = "year_rows" if config["type_scope"] == "year" else "population_rows"
        con.execute(f"CREATE OR REPLACE TEMP VIEW {view} AS SELECT * FROM crashes WHERE {scope}")
        for col in TYPE_COLUMNS:
            rows = query(
                con,
                f"""SELECT
                    count(*) FILTER (WHERE {col} IS NULL OR lower(trim(CAST({col} AS VARCHAR))) IN ({','.join(repr(x) for x in sorted(UNKNOWN))})) AS missing,
                    count(*) FILTER (WHERE lower(trim(CAST({col} AS VARCHAR))) IN ({UNKNOWN_SQL})) AS unknown_code,
                    count(*) FILTER (WHERE lower(trim(CAST({col} AS VARCHAR)))='unspecified') AS default_unspecified
                    FROM {view}""",
            )[0]
            suffix = "before_vehicle_filter" if pid == 1 else "in_population"
            add(f"year_{yr}_{col}_missing_or_unknown_rows_{suffix}", rows[0])
            add(f"year_{yr}_{col}_explicit_unknown_or_unspecified_rows_{suffix}", rows[1])
            add(f"year_{yr}_{col}_unspecified_default_rows_{suffix}", rows[2])
        unknown_condition = " OR ".join(
            f"lower(trim(CAST({col} AS VARCHAR))) IN ({UNKNOWN_SQL})"
            for col in TYPE_COLUMNS
        )
        unknown_rows = query(
            con,
            f"SELECT count(*) FROM {view} WHERE {unknown_condition}",
        )[0][0]
        add(f"year_{yr}_rows_with_any_explicit_unknown_vehicle_code_{suffix}", unknown_rows)

    with (OUT / f"check_{pid}.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(facts)

with (OUT / "year_coverage.json").open("w") as f:
    json.dump(
        {str(y): {"first": str(v["first"]), "last": str(v["last"]), "partial": v["partial"], "rows": v["rows"]} for y, v in year_info.items()},
        f,
        indent=2,
    )
