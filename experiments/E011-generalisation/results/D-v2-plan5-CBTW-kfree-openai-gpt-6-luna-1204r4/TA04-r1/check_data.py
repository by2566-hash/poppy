import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
PARQUET = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
DISTRACTION = [
    "Driver Inattention/Distraction",
    "Texting",
    "Cell Phone (hand-Held)",
    "Cell Phone (hands-free)",
    "Other Electronic Device",
    "Using On Board Navigation Device",
    "Outside Car Distraction",
    "Passenger Distraction",
    "Eating or Drinking",
    "Listening/Using Headphones",
]
UNKNOWN = {"unknown", "unspecified", "not reported", "not known", "n/a", "na", "none", "null", "nan"}
IMPOSSIBLE = {"1", "80"}


def quote_ident(name):
    return '"' + name.replace('"', '""') + '"'


con = duckdb.connect()
path = str(PARQUET).replace("'", "''")
date_bounds = con.execute(
    f"SELECT min(crash_date), max(crash_date) FROM read_parquet('{path}')"
).fetchone()
minimum, maximum = date_bounds
min_year, max_year = minimum.year, maximum.year
first_full = min_year if (minimum.month, minimum.day) == (1, 1) else min_year + 1
last_full = max_year if (maximum.month, maximum.day) == (12, 31) else max_year - 1
years = list(range(first_full, last_full + 1)) if first_full <= last_full else []
year_predicate = f"year(crash_date) BETWEEN {first_full} AND {last_full}" if years else "FALSE"
columns = ", ".join(quote_ident(c) for c in FACTORS)
rows = con.execute(
    f"SELECT year(crash_date) AS yr, {columns} FROM read_parquet('{path}') WHERE {year_predicate} ORDER BY crash_date"
).fetchdf()

facts = []


def add(fact, value):
    facts.append((fact, str(value)))


add("file_earliest_crash_date", minimum)
add("file_latest_crash_date", maximum)
add("partial_endpoint_years_excluded", ", ".join(str(y) for y in sorted({min_year, max_year} - set(years))) or "none")
add("complete_years_in_plan", ", ".join(map(str, years)) or "none")
add("population_rows_complete_years_total", len(rows))
for year in years:
    add(f"population_rows_{year}", int((rows.yr == year).sum()))

for col in FACTORS:
    series = rows[col]
    normalized = series.astype("string").str.strip()
    lower = normalized.str.lower()
    missing = series.isna() | normalized.eq("").fillna(False) | lower.isin(UNKNOWN | IMPOSSIBLE).fillna(False)
    add(f"{col}_missing_or_unknown_rows_total", int(missing.sum()))
    add(f"{col}_blank_or_unknown_or_impossible_default_rows_total", int((~series.isna() & (normalized.eq("").fillna(False) | lower.isin(UNKNOWN | IMPOSSIBLE).fillna(False))).sum()))
    add(f"{col}_impossible_numeric_code_rows_total", int((~series.isna() & lower.isin(IMPOSSIBLE).fillna(False)).sum()))
    # Report all observed labels, so unfamiliar/impossible codes can be recognized in the audit.
    observed = normalized[~missing].value_counts(dropna=False)
    for label, count in observed.items():
        add(f"{col}_observed_label_{label}", int(count))
    folded = normalized.str.casefold()
    for label in DISTRACTION:
        add(f"{col}_selected_{label}_rows_total", int((folded == label.casefold()).fillna(False).sum()))
    for year in years:
        yr = rows[rows.yr == year]
        values = yr[col]
        norm = values.astype("string").str.strip()
        low = norm.str.lower()
        miss = values.isna() | norm.eq("").fillna(False) | low.isin(UNKNOWN | IMPOSSIBLE).fillna(False)
        count = len(yr)
        add(f"{col}_missing_or_unknown_rows_{year}", int(miss.sum()))
        add(f"{col}_missing_or_unknown_share_{year}", f"{(miss.sum() / count if count else 0):.8f}")
        folded_year = norm.str.casefold()
        for label in DISTRACTION:
            add(f"{col}_selected_{label}_rows_{year}", int((folded_year == label.casefold()).fillna(False).sum()))

with (OUT / "check_1.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)
with (OUT / "check_2.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)
