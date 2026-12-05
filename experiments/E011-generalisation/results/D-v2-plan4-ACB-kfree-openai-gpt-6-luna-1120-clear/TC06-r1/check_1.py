import csv
from pathlib import Path

import duckdb


DATA = "data/crashes.parquet"
OUT = Path("out/check_1.csv")

con = duckdb.connect()
con.execute("SET threads = 4")

# Read only the plan's filter/grouping columns and only its calendar years.
rows = con.execute(
    """
    SELECT crash_date, number_of_cyclist_injured, borough
    FROM read_parquet(?)
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    """,
    [DATA],
).fetchall()

years = {year: {"period_rows": 0, "population_rows": 0, "dates": []} for year in range(2013, 2026)}
period_rows = 0
population_rows = 0
injury_missing = 0
injury_impossible = 0
injury_default_zero = 0
borough_missing = 0
borough_unknown_word = 0
borough_impossible = 0
borough_values = set()
allowed_boroughs = {"BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND"}
unknown_words = {"UNKNOWN", "UNSPECIFIED", "NOT KNOWN", "N/A", "NA", "NONE"}

for crash_date, cyclist_injured, borough in rows:
    year = crash_date.year
    period_rows += 1
    years[year]["period_rows"] += 1
    years[year]["dates"].append(crash_date)

    if cyclist_injured is None:
        injury_missing += 1
    elif cyclist_injured < 0:
        injury_impossible += 1
    elif cyclist_injured == 0:
        injury_default_zero += 1

    if cyclist_injured is None or cyclist_injured < 1:
        continue

    population_rows += 1
    years[year]["population_rows"] += 1
    if borough is None or not borough.strip():
        borough_missing += 1
        continue
    normalized = " ".join(borough.strip().upper().split())
    borough_values.add(normalized)
    if normalized in unknown_words:
        borough_unknown_word += 1
    elif normalized not in allowed_boroughs:
        borough_impossible += 1

facts = [
    ("period_rows_2013_2025", period_rows),
    ("population_rows_qualifying_crashes_2013_2025", population_rows),
    ("cyclist_injured_missing_in_period_rows", injury_missing),
    ("cyclist_injured_impossible_negative_in_period_rows", injury_impossible),
    ("cyclist_injured_at_default_zero_in_period_rows", injury_default_zero),
    ("borough_null_or_blank_in_population_rows", borough_missing),
    ("borough_unknown_word_markers_in_population_rows", borough_unknown_word),
    ("borough_impossible_or_nonstandard_in_population_rows", borough_impossible),
    ("borough_nonstandard_distinct_values_in_population_rows", "; ".join(sorted(borough_values - allowed_boroughs - unknown_words))),
]

all_dates = [date for stats in years.values() for date in stats["dates"]]
facts.extend([
    ("first_crash_date_in_plan_years", min(all_dates).isoformat() if all_dates else "none"),
    ("last_crash_date_in_plan_years", max(all_dates).isoformat() if all_dates else "none"),
])

for year, stats in years.items():
    facts.append((f"period_rows_{year}", stats["period_rows"]))
    facts.append((f"population_rows_{year}", stats["population_rows"]))
    if stats["dates"]:
        first = min(stats["dates"])
        last = max(stats["dates"])
        partial = first > first.replace(month=1, day=1) or last < last.replace(month=12, day=31)
        facts.append((f"coverage_{year}", f"{first.isoformat()} through {last.isoformat()}; {'partial' if partial else 'full'} calendar year"))
    else:
        facts.append((f"coverage_{year}", "no rows"))

with OUT.open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)
