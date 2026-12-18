import json
import re
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = {"", "unknown", "unspecified", "not known", "n/a", "na", "none", "null", "no data", "not reported", "0"}


def is_missing_type(value):
    if pd.isna(value):
        return True
    text = str(value).strip().lower()
    return text in UNKNOWN


def classify_truck(row):
    codes = [row[c] for c in TYPE_COLS]
    if any((not is_missing_type(x)) and "truck" in str(x).lower() for x in codes):
        return "truck label present"
    if any(not is_missing_type(x) for x in codes):
        return "no truck label; at least one other code present"
    return "unclassifiable; all five codes missing/unknown"


def add(rows, fact, value):
    rows.append({"fact": fact, "value": value})


def run_check(plan_id, columns):
    select = ["crash_date"] + columns
    select_sql = ", ".join(f'"{c}"' for c in select)
    frame = duckdb.sql(f"SELECT {select_sql} FROM read_parquet('{PARQUET.as_posix()}')").df()
    frame["crash_date"] = pd.to_datetime(frame["crash_date"])
    frame["year"] = frame["crash_date"].dt.year
    rows = []
    by_year = sorted(frame["year"].dropna().unique().tolist())
    add(rows, "years covered", ", ".join(map(str, by_year)))
    first = frame["crash_date"].min()
    last = frame["crash_date"].max()
    add(rows, "first and last crash dates", f"{first.date()} to {last.date()}")
    for year in by_year:
        part = frame[frame["year"] == year]
        add(rows, f"base crash rows in {year}", int(len(part)))
        start = pd.Timestamp(year=int(year), month=1, day=1)
        end = pd.Timestamp(year=int(year), month=12, day=31)
        add(rows, f"year coverage {year}", f"{part['crash_date'].min().date()} to {part['crash_date'].max().date()}; {'partial' if part['crash_date'].min() > start or part['crash_date'].max() < end else 'full calendar-year span'}")

    for col in columns:
        if col.startswith("vehicle_type_code"):
            miss = frame[col].map(is_missing_type)
            for year in by_year:
                part = frame[frame["year"] == year]
                mask = part[col].map(is_missing_type)
                add(rows, f"{col} missing/unknown share in {year}", f"{int(mask.sum())}/{len(part)} ({(mask.mean() * 100 if len(part) else 0):.3f}%)")
                values = part[col].dropna().astype(str).str.strip()
                defaults = values[values.str.lower().isin(UNKNOWN - {""})].value_counts()
                add(rows, f"{col} default/unknown codes in {year}", json.dumps({str(k): int(v) for k, v in defaults.items()}, sort_keys=True))
                truck_values = values[values.str.contains("truck", case=False, regex=False)].value_counts()
                add(rows, f"{col} selected truck-label code counts in {year}", json.dumps({str(k): int(v) for k, v in truck_values.items()}, sort_keys=True))
        elif col == "number_of_persons_killed":
            for year in by_year:
                part = frame[frame["year"] == year]
                missing = part[col].isna() | (part[col] < 0)
                add(rows, f"{col} missing/impossible rows in {year}", f"{int(missing.sum())}/{len(part)}")
                add(rows, f"{col} missing/impossible share in {year}", f"{(missing.mean() * 100 if len(part) else 0):.3f}%")

    if any(c in columns for c in TYPE_COLS):
        frame["truck_status"] = frame.apply(classify_truck, axis=1)
        for year in by_year:
            year_rows = frame.loc[frame["year"] == year]
            counts = year_rows["truck_status"].value_counts().to_dict()
            add(rows, f"truck involvement grouping rows in {year}", json.dumps({str(k): int(v) for k, v in counts.items()}, sort_keys=True))
            if plan_id == 3:
                truck_population = year_rows[year_rows["truck_status"] == "truck label present"]
                missing_death = truck_population["number_of_persons_killed"].isna() | (truck_population["number_of_persons_killed"] < 0)
                add(rows, f"truck-population rows in {year}", int(len(truck_population)))
                add(rows, f"number_of_persons_killed missing/impossible in truck population in {year}", f"{int(missing_death.sum())}/{len(truck_population)}")

    pd.DataFrame(rows, columns=["fact", "value"]).to_csv(OUT / f"check_{plan_id}.csv", index=False)


plans = {
    1: ["number_of_persons_killed", *TYPE_COLS],
    2: ["number_of_persons_killed", *TYPE_COLS],
    3: ["number_of_persons_killed", *TYPE_COLS],
}
for pid, cols in plans.items():
    run_check(pid, cols)
