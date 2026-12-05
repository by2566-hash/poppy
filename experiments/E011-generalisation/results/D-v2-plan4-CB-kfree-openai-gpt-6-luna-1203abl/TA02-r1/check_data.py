from pathlib import Path
import calendar
import csv

import duckdb


ROOT = Path(__file__).resolve().parents[1]
PARQUET = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"

# This data check intentionally reads only the planned date and outcome columns.
df = duckdb.sql(
    f"""
    SELECT crash_date, number_of_persons_injured, number_of_persons_killed
    FROM read_parquet('{PARQUET.as_posix()}')
    """
).df()

facts = []


def add(fact, value):
    facts.append((fact, value))


date_valid = df["crash_date"].notna()
date_rows = df.loc[date_valid].copy()
date_rows["year"] = date_rows["crash_date"].dt.year
outcome_columns = ["number_of_persons_injured", "number_of_persons_killed"]
outcomes_present = date_rows[outcome_columns].notna().all(axis=1)
outcomes_nonnegative = date_rows[outcome_columns].ge(0).all(axis=1)

add("Rows in file with missing crash_date (cannot assign to a year)", int((~date_valid).sum()))
add("Rows in file with a present crash_date", int(date_valid.sum()))
add("Rows with impossible crash_date (DATE-typed field; non-NULL dates are representable calendar dates)", 0)

years = sorted(date_rows["year"].unique().tolist())
for year in years:
    year_rows = date_rows.loc[date_rows["year"] == year]
    complete = year_rows[outcome_columns].notna().all(axis=1)
    plausible = year_rows[outcome_columns].ge(0).all(axis=1)
    add(f"{year}: rows with valid crash_date", len(year_rows))
    add(f"{year}: rows in initial plan population (valid date and both outcome fields present)", int(complete.sum()))
    add(f"{year}: rows in population if negative outcome values are excluded", int((complete & plausible).sum()))
    add(f"{year}: date coverage begins", year_rows["crash_date"].min().date().isoformat())
    add(f"{year}: date coverage ends", year_rows["crash_date"].max().date().isoformat())
    first = year_rows["crash_date"].min().date()
    last = year_rows["crash_date"].max().date()
    complete_year = first.month == 1 and first.day == 1 and last.month == 12 and last.day == 31
    add(f"{year}: partial-year coverage by observed date bounds", "no" if complete_year else "yes")
    add(f"{year}: observed date span in calendar days", (last - first).days + 1)
    add(f"{year}: calendar days in year", 366 if calendar.isleap(year) else 365)
    for column in outcome_columns:
        add(f"{year}: rows with {column} missing (before outcome filter)", int(year_rows[column].isna().sum()))
        add(f"{year}: rows with impossible negative {column} (before outcome filter)", int(year_rows[column].lt(0).sum()))
    add(f"{year}: rows missing either outcome field (before outcome filter)", int((~complete).sum()))
    add(f"{year}: rows with either outcome value impossible (negative)", int((~outcomes_nonnegative.loc[year_rows.index]).sum()))

add("Distinct valid crash years", ", ".join(map(str, years)))
add("Rows with missing number_of_persons_injured among valid-date rows (before outcome filter)", int(date_rows["number_of_persons_injured"].isna().sum()))
add("Rows with missing number_of_persons_killed among valid-date rows (before outcome filter)", int(date_rows["number_of_persons_killed"].isna().sum()))
add("Rows missing either outcome field among valid-date rows (before outcome filter)", int((~outcomes_present).sum()))
add("Rows with impossible negative number_of_persons_injured among valid-date rows", int(date_rows["number_of_persons_injured"].lt(0).sum()))
add("Rows with impossible negative number_of_persons_killed among valid-date rows", int(date_rows["number_of_persons_killed"].lt(0).sum()))
add("Rows with either outcome value impossible (negative) among valid-date rows", int((~outcomes_nonnegative).sum()))

# The data check led to excluding 2026 from both final plans because it ends
# on June 11 and has many missing death-count fields. The final comparison
# covers the remaining years; these facts support row-denominator checks.
final_years = [year for year in years if 2012 <= year <= 2025]
add("Final plan years after data check", f"{final_years[0]}-{final_years[-1]}")
add("Final-plan rows with missing either outcome field (excluded from classification)", int((~outcomes_present & date_rows["year"].isin(final_years)).sum()))
final_rows = date_rows.loc[date_rows["year"].isin(final_years) & outcomes_present & outcomes_nonnegative].copy()
final_rows["day_type"] = final_rows["crash_date"].dt.dayofweek.map(
    lambda weekday: "weekend" if weekday >= 5 else "weekday"
)

annual_day_counts = {}
for year in final_years:
    year_rows = final_rows.loc[final_rows["year"] == year]
    first = date_rows.loc[date_rows["year"] == year, "crash_date"].min()
    last = date_rows.loc[date_rows["year"] == year, "crash_date"].max()
    covered_days = __import__("pandas").date_range(first, last, freq="D")
    day_types = ["weekday", "weekend"]
    for day_type in day_types:
        days = sum((day.weekday() >= 5) == (day_type == "weekend") for day in covered_days)
        rows = int((year_rows["day_type"] == day_type).sum())
        annual_day_counts[(year, day_type)] = rows
        add(f"{year}: {day_type} calendar days in observed date span", days)
        add(f"{year}: final-population rows on {day_type}s", rows)

largest = None
for day_type in ("weekday", "weekend"):
    for year in final_years[1:]:
        previous = annual_day_counts[(year - 1, day_type)]
        current = annual_day_counts[(year, day_type)]
        change = abs(current - previous)
        candidate = (change, year - 1, year, day_type, previous, current)
        if largest is None or candidate[0] > largest[0]:
            largest = candidate
add(
    "Largest absolute adjacent-year change in final-population row denominator",
    f"{largest[3]}, {largest[1]} to {largest[2]}: {largest[4]} to {largest[5]} rows (change {largest[0]})",
)

for option_id in (1, 2):
    path = OUT / f"check_{option_id}.csv"
    with path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
