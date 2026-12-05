from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = {"", "UNKNOWN", "UNSPECIFIED", "NOT APPLICABLE", "N/A", "NA", "NULL", "NONE"}
TARGET = "AGGRESSIVE DRIVING/ROAD RAGE"

con = duckdb.connect()
source = str(PARQUET).replace("'", "''")
fields = ", ".join(f'"{col}"' for col in FACTORS)
df = con.execute(
    f"SELECT crash_date, {fields} FROM read_parquet('{source}')"
).fetchdf()
df["crash_date"] = pd.to_datetime(df["crash_date"], errors="coerce")
df["year"] = df["crash_date"].dt.year

facts = {1: [], 2: []}


def add(option, fact, value):
    facts[option].append({"fact": fact, "value": value})


date_valid = df[df["year"].notna()].copy()
add(1, "rows_missing_crash_date", int(df["year"].isna().sum()))
add(2, "rows_missing_crash_date", int(df["year"].isna().sum()))
add(1, "all_years_population_rows_with_usable_crash_date", len(date_valid))
add(2, "all_years_date_valid_rows_before_factor_filter", len(date_valid))

for col in FACTORS:
    raw = date_valid[col].astype("string")
    normalized = raw.str.strip().str.upper()
    missing = raw.isna() | normalized.isin(UNKNOWN)
    missing_count = int(missing.sum())
    add(1, f"all_years_{col}_missing_or_unknown_rows_and_share", f"{missing_count}; {missing_count / len(date_valid):.8f}")
    add(2, f"all_years_{col}_missing_or_unknown_rows_and_share_before_factor_filter", f"{missing_count}; {missing_count / len(date_valid):.8f}")
    for sentinel in ["<NULL>", "<BLANK>", *sorted(UNKNOWN - {""})]:
        count = int((raw.isna() if sentinel == "<NULL>" else normalized.eq("") if sentinel == "<BLANK>" else normalized.eq(sentinel)).sum())
        add(1, f"all_years_{col}_missing_sentinel_{sentinel}_rows", count)
        add(2, f"all_years_{col}_missing_sentinel_{sentinel}_rows_before_factor_filter", count)

for year, rows in date_valid.groupby("year", sort=True):
    year = int(year)
    start = rows["crash_date"].min().date().isoformat()
    end = rows["crash_date"].max().date().isoformat()
    partial = start != f"{year:04d}-01-01" or end != f"{year:04d}-12-31"
    add(1, f"year_{year}_all_date_valid_crash_rows", len(rows))
    add(1, f"year_{year}_date_coverage", f"{start} through {end}; partial_calendar_year={str(partial).lower()}")
    add(2, f"year_{year}_all_date_valid_crash_rows_before_factor_filter", len(rows))
    add(2, f"year_{year}_date_coverage", f"{start} through {end}; partial_calendar_year={str(partial).lower()}")

    per_column_missing = {}
    any_known = pd.Series(False, index=rows.index)
    any_target = pd.Series(False, index=rows.index)
    target_values = []
    for col in FACTORS:
        raw = rows[col].astype("string")
        normalized = raw.str.strip().str.upper()
        missing = raw.isna() | normalized.isin(UNKNOWN)
        per_column_missing[col] = missing
        any_known |= ~missing
        is_target = normalized.eq(TARGET).fillna(False)
        any_target |= is_target
        target_values.append(is_target)

        missing_count = int(missing.sum())
        add(1, f"year_{year}_{col}_missing_or_unknown_rows_and_share", f"{missing_count}; {missing_count / len(rows):.8f}")
        add(2, f"year_{year}_{col}_missing_or_unknown_rows_and_share_before_factor_filter", f"{missing_count}; {missing_count / len(rows):.8f}")
        for sentinel in ["<NULL>", "<BLANK>", *sorted(UNKNOWN - {""})]:
            count = int((raw.isna() if sentinel == "<NULL>" else normalized.eq("") if sentinel == "<BLANK>" else normalized.eq(sentinel)).sum())
            add(1, f"year_{year}_{col}_missing_sentinel_{sentinel}_rows", count)
            add(2, f"year_{year}_{col}_missing_sentinel_{sentinel}_rows_before_factor_filter", count)
        target_count = int(is_target.sum())
        add(1, f"year_{year}_{col}_target_label_rows", target_count)
        add(2, f"year_{year}_{col}_target_label_rows_before_factor_filter", target_count)

        # Record all nonmissing observed values per year to expose defaults and
        # category-specific recording shifts, without profiling any outcome.
        clean = normalized[~missing]
        for val, count in clean.value_counts().items():
            add(1, f"year_{year}_{col}_observed_value_{val}", int(count))
            add(2, f"year_{year}_{col}_observed_value_{val}", int(count))
        if len(clean):
            top_value = clean.value_counts().index[0]
            top_count = int(clean.value_counts().iloc[0])
            add(1, f"year_{year}_{col}_most_common_nonmissing_value_{top_value}", f"{top_count}; {top_count / len(rows):.8f} of all rows")
            add(2, f"year_{year}_{col}_most_common_nonmissing_value_{top_value}", f"{top_count}; {top_count / len(rows):.8f} of all rows")

    n_tagged = int(any_target.sum())
    n_known = int(any_known.sum())
    eligible_tagged = int((any_target & any_known).sum())
    add(1, f"year_{year}_population_crash_rows", len(rows))
    add(1, f"year_{year}_crashes_with_target_in_any_factor_slot", n_tagged)
    add(2, f"year_{year}_population_rows_after_factor_filter", n_known)
    add(2, f"year_{year}_crashes_with_target_and_known_factor", eligible_tagged)
    add(2, f"year_{year}_rows_excluded_for_no_known_factor", len(rows) - n_known)
    add(2, f"year_{year}_excluded_share_of_date_valid_rows", f"{(len(rows) - n_known) / len(rows):.8f}")

for option in (1, 2):
    pd.DataFrame(facts[option]).to_csv(OUT / f"check_{option}.csv", index=False)

print(f"Wrote checks for {len(date_valid):,} rows with usable crash_date across {date_valid['year'].nunique()} years.")
