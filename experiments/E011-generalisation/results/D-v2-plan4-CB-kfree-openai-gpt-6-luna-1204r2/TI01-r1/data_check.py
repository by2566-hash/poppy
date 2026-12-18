import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
YEARS = list(range(2013, 2026))
VEHICLE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
OUTCOME_COLS = ["number_of_persons_injured", "number_of_persons_killed"]
SELECT_COLS = ["crash_date", *VEHICLE_COLS, *OUTCOME_COLS]

con = duckdb.connect()
quoted = ", ".join(f'"{col}"' for col in SELECT_COLS)
df = con.execute(
    f"SELECT {quoted} FROM read_parquet(?) "
    "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'",
    [str(ROOT / "data" / "crashes.parquet")],
).fetchdf()
df["crash_date"] = pd.to_datetime(df["crash_date"])
df["year"] = df["crash_date"].dt.year

MISSING = {"", "UNSPECIFIED", "N/A", "NOT APPLICABLE", "NONE", "NULL"}
UNKNOWN_PATTERN = r"^(?:UNK|UNN|U/K|UNKNOWN|NOT(?:\b|\s))"
IMPOSSIBLE_OR_DEFAULT_PATTERN = r"(?:\d+|[-?]+)"
TAXI_CODES = {"TAXI"}
PRIVATE_CAR_CODES = {
    "SEDAN",
    "2 DR SEDAN",
    "4 DR SEDAN",
    "STATION WAGON/SPORT UTILITY VEHICLE",
    "SPORT UTILITY / STATION WAGON",
    "PASSENGER VEHICLE",
    "PASSENGER",
    "CAR",
    "CAR/SUV",
}


def normalized(series):
    return series.astype("string").str.strip().str.upper()


def is_missing(series):
    norm = normalized(series)
    return (
        series.isna()
        | norm.isin(MISSING)
        | norm.str.match(UNKNOWN_PATTERN, na=False)
        | norm.str.fullmatch(IMPOSSIBLE_OR_DEFAULT_PATTERN, na=False)
    )


norm_types = pd.DataFrame({col: normalized(df[col]) for col in VEHICLE_COLS})
taxi = norm_types.isin(TAXI_CODES).any(axis=1)
car = norm_types.isin(PRIVATE_CAR_CODES).any(axis=1)
target = taxi | car
outcome_missing = df[OUTCOME_COLS].isna().any(axis=1)


def add(rows, fact, value):
    rows.append({"fact": fact, "value": value})


for option in (1, 2):
    rows = []
    add(rows, "population_rows_2013_2025_before_vehicle_filter", int(len(df)))
    for year in YEARS:
        group = df["year"].eq(year)
        n = int(group.sum())
        add(rows, f"population_rows_{year}", n)
        if n:
            dates = df.loc[group, "crash_date"]
            first, last = dates.min().date().isoformat(), dates.max().date().isoformat()
            partial = first > f"{year}-01-01" or last < f"{year}-12-31"
            add(rows, f"coverage_{year}", json.dumps({"first_date": first, "last_date": last, "partial_calendar_year": bool(partial)}))
        else:
            add(rows, f"coverage_{year}", json.dumps({"first_date": None, "last_date": None, "partial_calendar_year": True, "no_rows": True}))

        taxi_n = int((group & taxi).sum())
        car_n = int((group & car).sum())
        if option == 1:
            add(rows, f"denominator_taxi_involved_crashes_{year}", taxi_n)
            add(rows, f"denominator_private_car_involved_crashes_{year}", car_n)
        else:
            add(rows, f"denominator_taxi_outcome_complete_crashes_{year}", int((group & taxi & ~outcome_missing).sum()))
            add(rows, f"denominator_private_car_outcome_complete_crashes_{year}", int((group & car & ~outcome_missing).sum()))

    for col in VEHICLE_COLS:
        miss = is_missing(df[col])
        add(rows, f"missing_or_default_{col}_before_vehicle_filter", int(miss.sum()))
        add(rows, f"missing_or_default_{col}_share_before_vehicle_filter", round(float(miss.mean()), 6) if len(df) else None)
        relevant = TAXI_CODES | PRIVATE_CAR_CODES
        observed = normalized(df[col]).value_counts()
        add(rows, f"recognized_vehicle_code_occurrences_{col}", json.dumps({code: int(observed.get(code, 0)) for code in sorted(relevant) if observed.get(code, 0)}))
    add(rows, "crashes_with_all_five_vehicle_codes_missing_or_default", int(pd.DataFrame({c: is_missing(df[c]) for c in VEHICLE_COLS}).all(axis=1).sum()))
    add(rows, "target_involved_crashes_union", int(target.sum()))
    add(rows, "target_involved_crashes_with_both_target_types", int((taxi & car).sum()))
    if option == 2:
        target_rows = target
        for col in OUTCOME_COLS:
            add(rows, f"missing_{col}_among_target_involved_crashes", int((target_rows & df[col].isna()).sum()))
        add(rows, "target_involved_crashes_missing_either_outcome_field", int((target_rows & outcome_missing).sum()))
        add(rows, "target_involved_crashes_with_complete_outcome_fields", int((target_rows & ~outcome_missing).sum()))

    pd.DataFrame(rows).to_csv(OUT / f"check_{option}.csv", index=False)
