import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
VEHICLE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
OUTCOME_COLS = {
    1: "number_of_persons_injured",
    2: "number_of_persons_killed",
}
SUV_RE = r"(?i)(?:\bSUV\b|SPORT[\s/-]*UTILITY|\bSUBURBAN\b|\bSUBN\b)"
CAR_RE = r"(?i)\bSEDAN\b"
UNKNOWN = {"", "UNKNOWN", "UNSPECIFIED", "NOT KNOWN", "NOT REPORTED", "N/A", "NA", "NONE", "NULL", "MISSING", "NO DATA"}


def missing_label_series(series):
    normalized = series.astype("string").str.strip().str.upper()
    return series.isna() | normalized.isin(UNKNOWN)


con = duckdb.connect()
cols = ["crash_date", *VEHICLE_COLS, *OUTCOME_COLS.values()]
projection = ", ".join(f'"{c}"' for c in cols)
df = con.execute(f"SELECT {projection} FROM read_parquet(?)", [str(ROOT / "data" / "crashes.parquet")]).df()
df["year"] = pd.to_datetime(df["crash_date"], errors="coerce").dt.year
df = df[df["year"].notna()].copy()
df["year"] = df["year"].astype(int)
is_suv_columns = [df[col].fillna("").astype(str).str.contains(SUV_RE, regex=True) & ~missing_label_series(df[col]) for col in VEHICLE_COLS]
is_car_columns = [df[col].fillna("").astype(str).str.contains(CAR_RE, regex=True) & ~missing_label_series(df[col]) for col in VEHICLE_COLS]
df["is_suv"] = pd.concat(is_suv_columns, axis=1).any(axis=1)
df["is_car"] = pd.concat(is_car_columns, axis=1).any(axis=1)
df["has_target"] = df["is_suv"] | df["is_car"]

for option_id, outcome in OUTCOME_COLS.items():
    facts = []

    def add(fact, value):
        facts.append({"fact": str(fact), "value": str(value)})

    add("plan_years", f"{df.year.min()}-{df.year.max()} (all years with nonmissing crash_date)")
    add("rows_with_missing_crash_date_excluded", int(con.execute(
        f"SELECT count(*) FROM read_parquet(?) WHERE crash_date IS NULL", [str(ROOT / "data" / "crashes.parquet")]
    ).fetchone()[0]))
    for year, group in df.groupby("year", sort=True):
        add(f"rows_in_year:{year}", len(group))
        add(f"date_range_in_year:{year}", f"{group.crash_date.min()} to {group.crash_date.max()}")
        add(f"qualifying_crashes_with_target_label:{year}", int(group.has_target.sum()))
        add(f"qualifying_crashes_involving_suv:{year}", int(group.is_suv.sum()))
        add(f"qualifying_crashes_involving_regular_car:{year}", int(group.is_car.sum()))
        add(f"qualifying_crashes_in_both_groups:{year}", int((group.is_suv & group.is_car).sum()))

    for col in VEHICLE_COLS:
        missing = missing_label_series(df[col])
        add(f"missing_or_unknown_rows:{col}", int(missing.sum()))
        for year, group in df.groupby("year", sort=True):
            year_missing = missing_label_series(group[col])
            add(f"missing_or_unknown_share:{col}:{year}", f"{year_missing.sum()}/{len(group)} = {year_missing.mean():.6f}")
            for label, regex in (("SUV", SUV_RE), ("regular_car", CAR_RE)):
                matched = group[col].fillna("").astype(str).str.contains(regex, regex=True)
                selected_counts = group.loc[matched, col].astype(str).value_counts()
                for value, count in selected_counts.items():
                    add(f"selected_label_count:{col}:{label}:{year}:{value}", int(count))

    out_missing = df[outcome].isna() | (pd.to_numeric(df[outcome], errors="coerce") < 0)
    add(f"missing_or_impossible_rows:{outcome}", int(out_missing.sum()))
    for year, group in df.groupby("year", sort=True):
        missing = group[outcome].isna() | (pd.to_numeric(group[outcome], errors="coerce") < 0)
        add(f"missing_or_impossible_rows:{outcome}:{year}", int(missing.sum()))
        add(f"missing_or_impossible_rows_in_target_population:{outcome}:{year}", int((missing & group.has_target).sum()))
    target_outcome_missing = df.loc[df.has_target, outcome].isna() | (pd.to_numeric(df.loc[df.has_target, outcome], errors="coerce") < 0)
    add(f"missing_or_impossible_rows_in_target_population:{outcome}", int(target_outcome_missing.sum()))

    pd.DataFrame(facts, columns=["fact", "value"]).to_csv(OUT / f"check_{option_id}.csv", index=False)
