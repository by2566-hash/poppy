import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = {
    "", "UNKNOWN", "UNK", "UNSPECIFIED", "NOT SPECIFIED", "NOT REPORTED",
    "N/A", "NA", "NULL", "NONE", "MISSING",
}


def is_missing(value):
    return value is None or str(value).strip().upper() in UNKNOWN


con = duckdb.connect()
df = con.execute(
    "SELECT crash_date, " + ", ".join(TYPE_COLUMNS) + " FROM read_parquet(?)",
    [str(DATA)],
).fetchdf()
facts = []


def add(fact, value):
    facts.append((fact, value))


valid_dates = df[df["crash_date"].notna()].copy()
valid_dates["year"] = valid_dates["crash_date"].dt.year
years = sorted(int(y) for y in valid_dates["year"].unique())
add("rows.total_records_with_missing_crash_date_unassignable_to_year", int(df["crash_date"].isna().sum()))
add("rows.population_all_records_with_year_in_file", int(len(valid_dates)))
add("coverage.earliest_crash_date_in_file", str(valid_dates["crash_date"].min().date()))
add("coverage.latest_crash_date_in_file", str(valid_dates["crash_date"].max().date()))

year_counts = valid_dates.groupby("year", sort=True).size()
for year in years:
    add(f"rows.year.{year}", int(year_counts.loc[year]))

if years:
    first = years[0]
    last = years[-1]
    first_date = valid_dates["crash_date"].min().date()
    last_date = valid_dates["crash_date"].max().date()
    partial = []
    if first_date.month != 1 or first_date.day != 1:
        partial.append(f"{first} begins on {first_date}")
    if last_date.month != 12 or last_date.day != 31:
        partial.append(f"{last} ends on {last_date}")
    add("coverage.years_covered_only_in_part", "; ".join(partial) if partial else "none apparent from observed date bounds")

for col in TYPE_COLUMNS:
    # Missing/default checks are on all rows in the represented years, before
    # the BUS selection is applied.
    col_missing = valid_dates[col].map(is_missing)
    add(f"missing.{col}.rows_in_years", int(col_missing.sum()))
    add(f"missing.{col}.share_in_years", f"{col_missing.mean():.8f}" if len(valid_dates) else "NA")
    unknown_counts = valid_dates.loc[col_missing, col].fillna("<NULL>").astype(str).value_counts()
    add(f"missing.{col}.labels_in_years", "; ".join(f"{label}={count}" for label, count in unknown_counts.items()) or "none")
    for year in years:
        yd = valid_dates[valid_dates["year"] == year]
        missing = yd[col].map(is_missing)
        add(f"missing.{col}.year.{year}.rows", int(missing.sum()))
        add(f"missing.{col}.year.{year}.share", f"{missing.mean():.8f}" if len(yd) else "NA")
        matched = yd[col].notna() & yd[col].astype("string").str.contains("BUS", case=False, regex=False, na=False)
        selected_values = yd.loc[matched, col].astype(str).value_counts().sort_index()
        add(f"selected_bus_values.{col}.year.{year}", "; ".join(f"{value}={int(count)}" for value, count in selected_values.items()) or "none")

for option_id in (1, 2):
    path = OUT / f"check_{option_id}.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
