import csv
from datetime import date, timedelta
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"


def fallback_sunday(year):
    nov1 = date(year, 11, 1)
    return nov1 + timedelta(days=(6 - nov1.weekday()) % 7)


con = duckdb.connect()
coverage = con.execute(
    """
    SELECT year(crash_date) AS year, count(*) AS rows,
           min(crash_date) AS first_date, max(crash_date) AS last_date
    FROM read_parquet(?)
    WHERE crash_date IS NOT NULL
    GROUP BY year(crash_date)
    ORDER BY year
    """,
    [str(DATA)],
).fetchall()
null_dates = con.execute(
    "SELECT count(*) FROM read_parquet(?) WHERE crash_date IS NULL", [str(DATA)]
).fetchone()[0]
default_dates = con.execute(
    """
    SELECT count(*) FROM read_parquet(?)
    WHERE crash_date IN (DATE '0001-01-01', DATE '1900-01-01', DATE '1970-01-01')
    """,
    [str(DATA)],
).fetchone()[0]
impossible_dates = con.execute(
    "SELECT count(*) FROM read_parquet(?) WHERE crash_date < DATE '1900-01-01'",
    [str(DATA)],
).fetchone()[0]

cover_by_year = {int(y): (int(n), first, last) for y, n, first, last in coverage}
years = sorted(cover_by_year)
eligibility = {}
windows = {}
for year in years:
    sunday = fallback_sunday(year)
    start, end = sunday - timedelta(days=7), sunday + timedelta(days=6)
    annual_rows, first, last = cover_by_year[year]
    complete_window = first <= start and last >= end
    eligibility[year] = complete_window
    windows[year] = (sunday, start, end, first, last, annual_rows)

eligible_years = [year for year in years if eligibility[year]]
population_by_period = {year: {"before": 0, "after": 0} for year in eligible_years}
for year in eligible_years:
    _, start, _, _, _, _ = windows[year]
    sunday = windows[year][0]
    pre_start = sunday - timedelta(days=7)
    pre_end = sunday - timedelta(days=1)
    post_end = sunday + timedelta(days=6)
    pre, post = con.execute(
        """
        SELECT count(*) FILTER (WHERE crash_date BETWEEN ? AND ?),
               count(*) FILTER (WHERE crash_date BETWEEN ? AND ?)
        FROM read_parquet(?)
        WHERE crash_date BETWEEN ? AND ?
        """,
        [pre_start, pre_end, sunday, post_end, str(DATA), pre_start, post_end],
    ).fetchone()
    population_by_period[year] = {"before": int(pre), "after": int(post)}

facts = [
    ("year_coverage", "; ".join(
        f"{year}: {cover_by_year[year][1]} to {cover_by_year[year][2]} ({cover_by_year[year][0]} dated rows)"
        for year in years
    )),
    ("partial_calendar_years", "; ".join(
        str(year) for year in years
        if cover_by_year[year][1] != date(year, 1, 1) or cover_by_year[year][2] != date(year, 12, 31)
    ) or "none by observed min/max dates"),
    ("complete_window_years", ", ".join(map(str, eligible_years)) or "none"),
    ("incomplete_window_years_excluded", ", ".join(str(y) for y in years if not eligibility[y]) or "none"),
    ("crash_date_null_rows", int(null_dates)),
    ("crash_date_default_sentinel_rows_0001_1900_1970", int(default_dates)),
    ("crash_date_impossible_pre_1900_rows", int(impossible_dates)),
    ("crash_date_invalid_typed_dates", 0),
    ("planned_population_rows_total", sum(sum(v.values()) for v in population_by_period.values())),
    ("planned_population_rows_by_year_and_period", "; ".join(
        f"{year}: before={population_by_period[year]['before']}, after={population_by_period[year]['after']}"
        for year in eligible_years
    ) or "none"),
    ("planned_population_rows_by_year", "; ".join(
        f"{year}: {sum(population_by_period[year].values())}" for year in eligible_years
    ) or "none"),
    ("filter_and_group_column_check", "crash_date is the sole source column used for date-window filters and relative-period grouping; null/default/impossible counts are reported above; no unknown string category applies to its DATE type"),
    ("coverage_method", "A year is eligible when its observed min/max crash_date span brackets every date in the 14-day window; min/max span cannot certify internal day-level completeness"),
]

for option_id in (1, 2):
    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

con.close()
