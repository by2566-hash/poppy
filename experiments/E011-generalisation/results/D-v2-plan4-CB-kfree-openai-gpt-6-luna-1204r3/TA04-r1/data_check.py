import csv
import os

import duckdb


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "crashes.parquet")
OUT = os.path.dirname(os.path.abspath(__file__))
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = [
    "", "unknown", "unspecified", "not reported", "not known", "not applicable",
    "n/a", "na", "none", "null", "nan", "-",
]


def sql_string(value):
    return "'" + value.replace("'", "''") + "'"


con = duckdb.connect()
cols = ", ".join(["crash_date"] + FACTORS)
rows = con.execute(
    f"SELECT {cols} FROM read_parquet({sql_string(DATA)}) WHERE crash_date IS NOT NULL"
).fetchdf()
rows["year"] = rows["crash_date"].dt.year
years = sorted(int(y) for y in rows["year"].dropna().unique())
facts = []


def add(fact, value):
    facts.append({"fact": fact, "value": str(value)})


def pd_usable(frame):
    usable = None
    for col in FACTORS:
        values = frame[col].astype("string").str.strip().str.lower()
        impossible = values.str.fullmatch(r"[-+]?\d+(\.\d+)?|\W+").fillna(False)
        col_usable = frame[col].notna() & ~values.isin(UNKNOWN) & ~impossible
        usable = col_usable if usable is None else (usable | col_usable)
    return usable


add("rows_with_nonnull_crash_date_all_years", len(rows))
add("calendar_years_present", ",".join(map(str, years)))
for year in years:
    yr = rows[rows["year"] == year]
    min_date = yr["crash_date"].min().date()
    max_date = yr["crash_date"].max().date()
    partial = min_date.strftime("%m-%d") != "01-01" or max_date.strftime("%m-%d") != "12-31"
    add(f"year_{year}_row_count", len(yr))
    add(f"year_{year}_date_range", f"{min_date} through {max_date}")
    add(f"year_{year}_partial_by_observed_endpoints", partial)

    for col in FACTORS:
        values = yr[col]
        normalized = values.astype("string").str.strip().str.lower()
        null_count = int(values.isna().sum())
        blank_count = int((normalized == "").fillna(False).sum())
        unknown_count = int(normalized.isin(UNKNOWN[1:]).fillna(False).sum())
        # "Unspecified" is the principal default-like code in this field.
        unspecified_count = int((normalized == "unspecified").fillna(False).sum())
        add(f"year_{year}_{col}_null_rows", null_count)
        add(f"year_{year}_{col}_blank_rows", blank_count)
        add(f"year_{year}_{col}_unknown_or_not_informative_rows", unknown_count)
        add(f"year_{year}_{col}_unspecified_default_rows", unspecified_count)
        # The schema gives no closed list of permitted labels. Record values that
        # are not ordinary text categories only as a data-quality diagnostic.
        odd_count = int((normalized.str.fullmatch(r"[-+]?\d+(\.\d+)?|\W+").fillna(False)).sum())
        add(f"year_{year}_{col}_nontext_or_punctuation_only_rows", odd_count)

    any_usable = pd_usable(yr)
    add(f"year_{year}_rows_with_at_least_one_informative_factor", int(any_usable.sum()))
    add(f"year_{year}_rows_with_no_informative_factor", int((~any_usable).sum()))
    add(
        f"year_{year}_rows_with_no_informative_factor_share",
        f"{(~any_usable).sum() / len(yr):.6f}" if len(yr) else "NA",
    )

final_years = rows[rows["year"].between(2013, 2025)]
final_usable = pd_usable(final_years)
add("final_years_2013_2025_all_crash_rows", len(final_years))
add("final_years_2013_2025_rows_with_informative_factor", int(final_usable.sum()))
add("final_years_2013_2025_rows_without_informative_factor", int((~final_usable).sum()))

# Counts of rows whose crash_date is null are outside any year-specific population.
all_dates = con.execute(
    f"SELECT COUNT(*) FROM read_parquet({sql_string(DATA)}) WHERE crash_date IS NULL"
).fetchone()[0]
add("rows_with_null_crash_date_excluded_from_year_grouping", all_dates)

for option_id in (1, 2):
    path = os.path.join(OUT, f"check_{option_id}.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(facts)
