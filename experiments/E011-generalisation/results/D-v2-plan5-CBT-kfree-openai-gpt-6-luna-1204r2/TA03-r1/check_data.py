import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
PLACEHOLDERS = {
    "", "unknown", "unspecified", "unidentified", "not reported",
    "not known", "n/a", "na", "none", "null", "missing",
}


def record(rows, fact, value):
    rows.append({"fact": fact, "value": str(value)})


con = duckdb.connect()
data_sql_path = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{data_sql_path}')")
years = con.execute(
    "SELECT MIN(year(crash_date)), MAX(year(crash_date)) FROM crashes WHERE crash_date >= DATE '2013-01-01'"
).fetchone()
first_year, last_year = years
if first_year is None:
    raise ValueError("No dated crash rows in or after 2013")

base = con.execute(
    """
    SELECT year(crash_date) AS yr, crash_date,
           contributing_factor_vehicle_1, contributing_factor_vehicle_2,
           contributing_factor_vehicle_3, contributing_factor_vehicle_4,
           contributing_factor_vehicle_5
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01'
    """
).df()
base["yr"] = base["yr"].astype(int)
for col in FACTORS:
    base[col] = base[col].astype("string")

speed_mask = pd.Series(False, index=base.index)
for col in FACTORS:
    speed_mask |= base[col].str.strip().str.casefold().eq("unsafe speed").fillna(False)
factor_masks = {}
for col in FACTORS:
    normalized = base[col].str.strip().str.casefold()
    factor_masks[col] = base[col].isna() | normalized.isin(PLACEHOLDERS)
any_usable = pd.Series(False, index=base.index)
for col in FACTORS:
    any_usable |= ~factor_masks[col]

checks = {i: [] for i in (1, 2, 3)}
for rows in checks.values():
    record(rows, "analysis_years", f"{first_year}-{last_year}; calendar years derived from crash_date")
    record(rows, "file_coverage_start_end_in_plan_years", f"{base.crash_date.min().date()} to {base.crash_date.max().date()}")

for yr in range(int(first_year), int(last_year) + 1):
    yearly = base[base.yr == yr]
    ym = yearly.crash_date.min().date()
    yx = yearly.crash_date.max().date()
    full = (ym.month, ym.day) == (1, 1) and (yx.month, yx.day) == (12, 31)
    for rows in checks.values():
        record(rows, f"year_{yr}_date_coverage", f"{ym} to {yx}; {'full calendar year' if full else 'partial calendar year'}")
        record(rows, f"year_{yr}_all_dated_crash_rows_before_factor_filter", len(yearly))
        record(rows, f"year_{yr}_speed_factor_crash_rows_any_of_5", int(speed_mask.loc[yearly.index].sum()))
        record(rows, f"year_{yr}_crashes_with_any_usable_factor_entry", int(any_usable.loc[yearly.index].sum()))
        record(rows, f"year_{yr}_crashes_with_no_usable_factor_entry", int((~any_usable.loc[yearly.index]).sum()))

for col in FACTORS:
    bad = factor_masks[col]
    for rows in checks.values():
        record(rows, f"{col}_missing_or_placeholder_rows_before_factor_filter_2013_plus", int(bad.sum()))
        record(rows, f"{col}_missing_or_placeholder_share_before_factor_filter_2013_plus", f"{bad.mean():.6f}")
    values = base[col].dropna().str.strip().str.casefold().value_counts()
    placeholder_counts = {k: int(values.get(k, 0)) for k in sorted(PLACEHOLDERS) if int(values.get(k, 0)) > 0}
    for rows in checks.values():
        record(rows, f"{col}_placeholder_values_and_row_counts_2013_plus", json.dumps(placeholder_counts, sort_keys=True))
        record(rows, f"{col}_Unsafe_Speed_rows_2013_plus", int(base[col].str.strip().str.casefold().eq("unsafe speed").fillna(False).sum()))
    for yr in range(int(first_year), int(last_year) + 1):
        yearly = base[base.yr == yr]
        ym = yearly[col]
        missing = factor_masks[col].loc[yearly.index]
        speed_col = ym.str.strip().str.casefold().eq("unsafe speed").fillna(False)
        for rows in checks.values():
            record(rows, f"year_{yr}_{col}_missing_or_placeholder_share", f"{missing.mean():.6f}")
            record(rows, f"year_{yr}_{col}_Unsafe_Speed_rows", int(speed_col.sum()))

factor_predicate = " OR ".join(
    f"lower(trim(coalesce({col}, ''))) = 'unsafe speed'" for col in FACTORS
)
injury_missing = con.execute(
    f"""
    SELECT year(crash_date) AS yr, COUNT(*) FILTER (WHERE number_of_persons_injured IS NULL) AS missing_rows
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND ({factor_predicate})
    GROUP BY year(crash_date)
    """
).df()
injury_missing = dict(zip(injury_missing.yr.astype(int), injury_missing.missing_rows.astype(int)))
for yr in range(int(first_year), int(last_year) + 1):
    record(checks[3], f"year_{yr}_crash_rows_with_persons_injured_null_among_speed_factor_population", injury_missing.get(yr, 0))

for idx, rows in checks.items():
    pd.DataFrame(rows, columns=["fact", "value"]).to_csv(OUT / f"check_{idx}.csv", index=False)

con.close()
