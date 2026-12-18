import duckdb
import pandas as pd

DATA = "data/crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
YEARS = list(range(2013, 2026))
UNKNOWN_WORDS = {"unspecified", "unknown", "not known", "not reported", "n/a", "na", "null"}

con = duckdb.connect()
fields = ", ".join(["year(crash_date) AS yr", *[f'"{c}"' for c in FACTORS]])
df = con.execute(
    f"SELECT {fields} FROM read_parquet('{DATA}') "
    "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
).fetchdf()
facts = []
alcohol_population_counts = {}

def add(fact, value):
    facts.append({"fact": fact, "value": str(value)})

add("included_years", "2013-2025; full calendar years only")
add("coverage_min_date", "2012-07-01 (2012 is partial)")
add("coverage_max_date", "2026-06-11 (2026 is partial)")
add("excluded_partial_year_row_counts", "2012: 100545; 2026: 36424")

for year in YEARS:
    y = df[df.yr == year]
    add(f"rows_{year}_all_crashes", len(y))
    alcohol_by_col = {}
    for col in FACTORS:
        s = y[col]
        text = s.astype("string").str.strip()
        normalized = text.str.lower()
        impossible = text.isin({"1", "80"}).fillna(False)
        missing = s.isna() | text.eq("").fillna(False) | normalized.isin(UNKNOWN_WORDS).fillna(False) | impossible
        add(f"{col}_{year}_missing_count", int(missing.sum()))
        add(f"{col}_{year}_missing_share", f"{missing.mean():.8f}")
        add(f"{col}_{year}_unspecified_default_count", int(normalized.eq("unspecified").fillna(False).sum()))
        add(f"{col}_{year}_empty_count", int(text.eq("").fillna(False).sum()))
        add(f"{col}_{year}_null_count", int(s.isna().sum()))
        add(f"{col}_{year}_alcohol_involvement_count", int(text.eq("Alcohol Involvement").fillna(False).sum()))
        add(f"{col}_{year}_nonstandard_1_count", int(text.eq("1").fillna(False).sum()))
        add(f"{col}_{year}_nonstandard_80_count", int(text.eq("80").fillna(False).sum()))
        alcohol_by_col[col] = text.eq("Alcohol Involvement").fillna(False)
    any_alcohol = pd.DataFrame(alcohol_by_col).any(axis=1)
    add(f"{year}_crashes_with_alcohol_in_any_factor", int(any_alcohol.sum()))
    alcohol_population_counts[year] = int(any_alcohol.sum())

# Per-year population denominator changes, based only on check counts.
row_counts = {year: int((df.yr == year).sum()) for year in YEARS}
add("rows_2013_2025_all_crashes_total", sum(row_counts.values()))
add("rows_2013_2025_alcohol_recorded_any_factor_total", sum(alcohol_population_counts.values()))
changes = [(abs(row_counts[y] - row_counts[y - 1]), y - 1, y, row_counts[y] - row_counts[y - 1])
           for y in YEARS[1:]]
largest = max(changes)
add("largest_neighboring_year_row_count_change", f"{largest[1]} to {largest[2]}: {largest[3]:+d} rows")
add("largest_neighboring_year_row_count_change_absolute", largest[0])

check = pd.DataFrame(facts)
check.to_csv("out/check_1.csv", index=False)
check.to_csv("out/check_2.csv", index=False)
