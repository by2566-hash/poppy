import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
MISSING_WORDS = {"unknown", "unspecified", "n/a", "na", "none", "null", "not reported", "not known"}

connection = duckdb.connect()
columns = ", ".join(["crash_date", *FACTORS])
data = connection.execute(
    f"SELECT {columns} FROM read_parquet(?)",
    [str(ROOT / "data" / "crashes.parquet")],
).fetchdf()
data["year"] = data["crash_date"].dt.year
records = []


def add(fact, value):
    records.append({"fact": fact, "value": value})


years = sorted(int(year) for year in data["year"].dropna().unique())
add("rows_without_crash_date_unassignable_to_calendar_year", int(data["crash_date"].isna().sum()))
add("years_present", ", ".join(map(str, years)))
dated = data[data["year"].notna()]
add("rows_total_in_plan_years", len(dated))
add("date_range_in_plan_years", f"{dated['crash_date'].min().date()} to {dated['crash_date'].max().date()}")

for year in years:
    year_rows = data[data["year"] == year]
    first = year_rows["crash_date"].min().date()
    last = year_rows["crash_date"].max().date()
    add(f"rows_{year}", len(year_rows))
    add(f"observed_date_range_{year}", f"{first} to {last}")
    jan1 = first.replace(month=1, day=1)
    dec31 = last.replace(month=12, day=31)
    partial = first > jan1 or last < dec31
    add(f"partial_year_by_observed_date_bounds_{year}", "yes" if partial else "no")

    for column in FACTORS:
        normalized = year_rows[column].astype("string").str.strip().str.casefold()
        missing = year_rows[column].isna() | normalized.eq("").fillna(False) | normalized.isin(MISSING_WORDS).fillna(False)
        unspecified = normalized.eq("unspecified").fillna(False)
        add(f"missing_or_unknown_{column}_{year}", int(missing.sum()))
        add(f"default_unspecified_{column}_{year}", int(unspecified.sum()))

final_years = [year for year in years if 2013 <= year <= 2025]
final_rows = data[data["year"].isin(final_years)]
add("rows_in_final_years_2013_2025", len(final_rows))
for column in FACTORS:
    normalized = final_rows[column].astype("string").str.strip().str.casefold()
    missing = final_rows[column].isna() | normalized.eq("").fillna(False) | normalized.isin(MISSING_WORDS).fillna(False)
    unspecified = normalized.eq("unspecified").fillna(False)
    add(f"missing_or_unknown_{column}_2013_2025", int(missing.sum()))
    add(f"missing_or_unknown_share_{column}_2013_2025", f"{missing.mean():.6f}")
    add(f"default_unspecified_{column}_2013_2025", int(unspecified.sum()))

for option_id in (1, 2):
    with (OUT / f"check_{option_id}.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(records)

print(f"Wrote plan-scoped checks for {len(dated)} dated rows across {len(years)} years")
