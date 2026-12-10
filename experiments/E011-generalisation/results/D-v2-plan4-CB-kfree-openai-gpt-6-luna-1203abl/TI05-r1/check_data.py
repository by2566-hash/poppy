import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
YEARS = (2024, 2025)
GEO = "upper(trim(coalesce(borough, ''))) = 'MANHATTAN' AND latitude >= 40.70 AND latitude <= 40.768"
MISSING_TEXT = "upper(trim(coalesce(borough, ''))) IN ('', 'UNKNOWN', 'UNSPECIFIED', 'N/A', 'NA', 'NULL', 'NOT REPORTED')"


def run_check(option_id, plan):
    con = duckdb.connect()
    injury_field = ", number_of_persons_injured" if option_id == 2 else ""
    con.execute(f"CREATE VIEW crashes AS SELECT crash_date, borough, latitude{injury_field} FROM read_parquet('{DATA.as_posix()}')")
    years = ", ".join(map(str, YEARS))
    rows = []

    def add(fact, value):
        rows.append((fact, str(value)))

    year_counts = con.execute(
        f"""SELECT year(crash_date) AS yr, count(*) AS n
            FROM crashes WHERE year(crash_date) IN ({years}) AND {GEO}
            GROUP BY yr ORDER BY yr"""
    ).fetchall()
    year_count_map = {int(y): int(n) for y, n in year_counts}
    all_year_counts = con.execute(
        f"""SELECT year(crash_date) AS yr, count(*) AS n
            FROM crashes WHERE year(crash_date) IN ({years})
            GROUP BY yr ORDER BY yr"""
    ).fetchall()
    for year in YEARS:
        n = year_count_map.get(year, 0)
        add(f"population_rows_{year}_after_geography", n)
        add(f"rows_in_year_{year}_before_geography_filters", dict(all_year_counts).get(year, 0))
        month_info = con.execute(
            """SELECT count(DISTINCT month(crash_date)), min(crash_date), max(crash_date)
               FROM crashes WHERE year(crash_date) = ?""", [year]
        ).fetchone()
        months, first_date, last_date = month_info
        add(f"months_present_in_file_year_{year}", months or 0)
        add(f"first_date_in_file_year_{year}", first_date or "none")
        add(f"last_date_in_file_year_{year}", last_date or "none")
        add(f"year_{year}_is_partial", bool(not first_date or first_date.month != 1 or first_date.day != 1 or last_date.month != 12 or last_date.day != 31))

    for year in YEARS:
        year_base = f"year(crash_date) = {year}"
        borough_counts = con.execute(
            f"""SELECT count(*) FILTER (WHERE borough IS NULL) AS nulls,
                       count(*) FILTER (WHERE {MISSING_TEXT}) AS missing_or_unknown,
                       count(*) FILTER (WHERE upper(trim(coalesce(borough, ''))) IN ('0', 'NAN')) AS default_like
                FROM crashes WHERE {year_base}"""
        ).fetchone()
        add(f"borough_missing_or_unknown_rows_{year}_before_borough_filter", borough_counts[1])
        add(f"borough_NULL_rows_{year}_before_borough_filter", borough_counts[0])
        add(f"borough_default_like_rows_{year}_before_borough_filter", borough_counts[2])

        lat_counts = con.execute(
            f"""SELECT count(*) FILTER (WHERE latitude IS NULL) AS nulls,
                       count(*) FILTER (WHERE latitude IS NOT NULL AND (latitude < -90 OR latitude > 90)) AS impossible,
                       count(*) FILTER (WHERE latitude = 0) AS zero_default
                FROM crashes WHERE {year_base}"""
        ).fetchone()
        add(f"latitude_NULL_rows_{year}_before_latitude_filter", lat_counts[0])
        add(f"latitude_impossible_rows_{year}_before_latitude_filter", lat_counts[1])
        add(f"latitude_zero_default_rows_{year}_before_latitude_filter", lat_counts[2])
        manhattan_lat = con.execute(
            f"""SELECT count(*) FILTER (WHERE latitude IS NULL) AS nulls,
                       count(*) FILTER (WHERE latitude = 0) AS zero_default,
                       count(*) FILTER (WHERE latitude IS NOT NULL AND (latitude < 40.70 OR latitude > 40.768)) AS outside_zone_band
                FROM crashes WHERE {year_base} AND upper(trim(coalesce(borough, ''))) = 'MANHATTAN'"""
        ).fetchone()
        add(f"Manhattan_rows_{year}_latitude_NULL_excluded", manhattan_lat[0])
        add(f"Manhattan_rows_{year}_latitude_zero_default_excluded", manhattan_lat[1])
        add(f"Manhattan_rows_{year}_latitude_outside_zone_band_excluded", manhattan_lat[2])

        if option_id == 2:
            injury_missing = con.execute(
                f"""SELECT count(*) FROM crashes WHERE {year_base} AND {GEO}
                       AND number_of_persons_injured IS NULL"""
            ).fetchone()[0]
            add(f"number_of_persons_injured_missing_rows_{year}_in_geographic_population", injury_missing)

        monthly_counts = con.execute(
            f"""SELECT month(crash_date), count(*) FROM crashes
                WHERE {year_base} AND {GEO} GROUP BY 1 ORDER BY 1"""
        ).fetchall()
        for month in range(1, 13):
            add(f"population_rows_{year}_{month:02d}_after_geography", dict(monthly_counts).get(month, 0))

    # Ensure the check contains only row coverage and data-quality facts, never outcome values or sums.
    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(rows)


if __name__ == "__main__":
    for option_id in (1, 2):
        plan = json.loads((OUT / f"plan_{option_id}.json").read_text())
        run_check(option_id, plan)
