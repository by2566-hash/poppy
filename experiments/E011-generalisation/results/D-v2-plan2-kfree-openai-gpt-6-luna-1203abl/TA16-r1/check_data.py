import csv
import duckdb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
SOURCE = (ROOT / "data" / "crashes.parquet").as_posix().replace("'", "''")
con = duckdb.connect()
rows = con.execute(
    "SELECT crash_date, " + ", ".join(FACTORS) +
    f" FROM read_parquet('{SOURCE}')"
).fetchdf()
rows["crash_date"] = __import__("pandas").to_datetime(rows["crash_date"], errors="coerce")
dated = rows[rows["crash_date"].notna()].copy()
dated["year"] = dated["crash_date"].dt.year
valid = dated[dated["year"].between(2013, 2025)].copy()
facts = []

def add(fact, value):
    facts.append((fact, value))

add("rows_with_null_or_unparseable_crash_date_excluded_from_yearly_analysis", int(rows["crash_date"].isna().sum()))
add("rows_excluded_as_partial_2012_year", int((dated["year"] == 2012).sum()))
add("rows_excluded_as_partial_2026_year", int((dated["year"] == 2026).sum()))
add("rows_in_final_population_with_valid_crash_date_year", len(valid))
add("final_years_in_scope", ",".join(str(y) for y in sorted(valid["year"].unique())))
add("crash_date_earliest_in_final_population", valid["crash_date"].min().date().isoformat())
add("crash_date_latest_in_final_population", valid["crash_date"].max().date().isoformat())
add("crash_date_default_1900_01_01_count", int((valid["crash_date"].dt.strftime("%Y-%m-%d") == "1900-01-01").sum()))

unknown = {"unknown", "unspecified", "not specified", "not applicable", "n/a", "na", "none"}
for col in FACTORS:
    s = valid[col].astype("string").str.strip()
    lower = s.str.lower()
    null_count = int(s.isna().sum())
    blank_count = int((s.notna() & s.eq("")).sum())
    unknown_count = int(lower.isin(unknown).sum())
    unspecified_count = int(lower.eq("unspecified").sum())
    numeric_code_count = int(s.isin({"1", "80"}).sum())
    add(f"{col}_null_count", null_count)
    add(f"{col}_blank_count", blank_count)
    add(f"{col}_unknown_or_unspecified_count", unknown_count)
    add(f"{col}_unspecified_default_count", unspecified_count)
    add(f"{col}_unexpected_numeric_code_count", numeric_code_count)

any_missing = valid[FACTORS].apply(
    lambda col: col.astype("string").str.strip().isna() |
    col.astype("string").str.strip().eq("") |
    col.astype("string").str.strip().str.lower().isin(unknown) |
    col.astype("string").str.strip().isin({"1", "80"})
).any(axis=1)
all_missing = valid[FACTORS].apply(
    lambda col: col.astype("string").str.strip().isna() |
    col.astype("string").str.strip().eq("") |
    col.astype("string").str.strip().str.lower().isin(unknown) |
    col.astype("string").str.strip().isin({"1", "80"})
).all(axis=1)
add("rows_with_any_factor_missing_blank_unknown_or_unexpected_numeric_code", int(any_missing.sum()))
add("rows_with_all_five_factors_missing_blank_unknown_or_unexpected_numeric_code", int(all_missing.sum()))

for year, group in valid.groupby("year", sort=True):
    add(f"year_{year}_rows", len(group))
    add(f"year_{year}_first_crash_date", group["crash_date"].min().date().isoformat())
    add(f"year_{year}_last_crash_date", group["crash_date"].max().date().isoformat())

for plan_id in (1, 2):
    with (ROOT / "out" / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
