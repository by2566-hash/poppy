from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
MISSING_MARKERS = ("", "UNSPECIFIED", "UNKNOWN", "N/A", "NA", "NOT APPLICABLE")


def qident(name):
    return '"' + name.replace('"', '""') + '"'


con = duckdb.connect()
parquet_path = str(PARQUET).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{parquet_path}')")
facts = []


def record(fact, value):
    facts.append({"fact": fact, "value": str(value)})


# A missing crash date cannot be assigned to any planned year and is therefore
# checked before applying the date/year filter.
record(
    "crash_date_missing_before_year_filter",
    con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0],
)

years = con.execute(
    """
    SELECT year(crash_date) AS year, count(*) AS rows,
           min(crash_date) AS first_date, max(crash_date) AS last_date
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01'
    GROUP BY year ORDER BY year
    """
).fetchdf()
record("years_with_crashes_since_2013", ",".join(str(int(y)) for y in years["year"]))
record("population_rows_since_2013", int(years["rows"].sum()))

for row in years.itertuples(index=False):
    record(f"population_rows_{int(row.year)}", int(row.rows))
    record(f"date_coverage_{int(row.year)}", f"{row.first_date} through {row.last_date}")

    for col in FACTORS:
        field = qident(col)
        marker_sql = ",".join("'" + marker.replace("'", "''") + "'" for marker in MISSING_MARKERS)
        stats = con.execute(
            f"""
            SELECT count(*) FILTER (
                       WHERE {field} IS NULL
                          OR upper(trim(CAST({field} AS VARCHAR))) IN ({marker_sql})
                   ) AS missing,
                   count(*) FILTER (
                       WHERE upper(trim(CAST({field} AS VARCHAR))) = 'UNSPECIFIED'
                   ) AS unspecified
            FROM crashes
            WHERE year(crash_date) = ? AND crash_date >= DATE '2013-01-01'
            """,
            [int(row.year)],
        ).fetchone()
        record(f"{col}_missing_{int(row.year)}", stats[0])
        record(f"{col}_default_unspecified_{int(row.year)}", stats[1])

    # A crash with all five factor entries missing has no factor information;
    # it remains in the population and cannot be positively tagged as speeding.
    all_missing = " AND ".join(
        f"({qident(col)} IS NULL OR upper(trim(CAST({qident(col)} AS VARCHAR))) IN ({marker_sql}))"
        for col in FACTORS
    )
    no_factor_rows = con.execute(
        f"""
        SELECT count(*) FROM crashes
        WHERE year(crash_date) = ? AND crash_date >= DATE '2013-01-01'
          AND {all_missing}
        """,
        [int(row.year)],
    ).fetchone()[0]
    record(f"all_five_factors_missing_{int(row.year)}", no_factor_rows)

latest = int(years["year"].max())
last_date = pd.Timestamp(years.loc[years["year"] == latest, "last_date"].iloc[0]).date()
record("latest_year", latest)
record("latest_year_last_crash_date", last_date)
record("latest_year_is_partial", last_date < pd.Timestamp(f"{latest}-12-31").date())

pd.DataFrame(facts, columns=["fact", "value"]).to_csv(OUT / "check_1.csv", index=False)
pd.DataFrame(facts, columns=["fact", "value"]).to_csv(OUT / "check_2.csv", index=False)
