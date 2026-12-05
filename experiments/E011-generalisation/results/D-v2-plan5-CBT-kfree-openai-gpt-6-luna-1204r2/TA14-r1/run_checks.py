from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
MISSING_TEXT = {"", "UNKNOWN", "UNSPECIFIED", "NOT KNOWN", "NOT REPORTED", "N/A", "NA", "NONE", "NULL", "0", "-"}

con = duckdb.connect()
columns = ["crash_date", "number_of_persons_killed", *TYPE_COLUMNS]
select = ", ".join(f'"{column}"' for column in columns)
df = con.execute(f"SELECT {select} FROM read_parquet(?)", [str(PARQUET)]).df()
df["crash_date"] = pd.to_datetime(df["crash_date"])
df["year"] = df["crash_date"].dt.year
df["_truck_match"] = False
for column in TYPE_COLUMNS:
    values = df[column].astype("string").str.strip()
    df["_truck_match"] |= values.str.contains("TRUCK", case=False, regex=False, na=False)
    non_pickup_truck = values.str.contains("TRUCK", case=False, regex=False, na=False) & ~values.str.contains(r"\bPICK(?:[\s-]*UP)?[\s-]*TRUCK\b", case=False, regex=True, na=False)
    if "_nonpickup_match" not in df:
        df["_nonpickup_match"] = False
    df["_nonpickup_match"] |= non_pickup_truck

years = sorted(int(year) for year in df["year"].dropna().unique())
truck_rows = df[df["_truck_match"]]
nonpickup_rows = df[df["_nonpickup_match"]]


def is_missing(series):
    if pd.api.types.is_numeric_dtype(series):
        return series.isna()
    text = series.astype("string").str.strip()
    return series.isna() | text.str.upper().isin(MISSING_TEXT)


facts = []


def add(fact, value):
    facts.append({"fact": fact, "value": value})


add("rows across all years in file", len(df))
add("years represented", ", ".join(map(str, years)))
add("truck population definition for check", "At least one of five vehicle_type_code columns contains TRUCK, case-insensitively")
add("truck population rows across all years", len(truck_rows))
add("rows with all five vehicle type fields missing/default", int(pd.concat([is_missing(df[c]) for c in TYPE_COLUMNS], axis=1).all(axis=1).sum()))
truck_killed_missing = is_missing(truck_rows["number_of_persons_killed"])
add("truck population rows with number_of_persons_killed missing", int(truck_killed_missing.sum()))
add("non-pickup truck population definition for check", "At least one of five vehicle_type_code columns contains TRUCK, excluding labels matching PICK[ optional hyphen/space]UP TRUCK or PICK TRUCK")
add("non-pickup truck population rows across all years", len(nonpickup_rows))
nonpickup_killed_missing = is_missing(nonpickup_rows["number_of_persons_killed"])
add("non-pickup truck population rows with number_of_persons_killed missing", int(nonpickup_killed_missing.sum()))
final_year_df = df[df["year"].between(2016, 2025)]
final_all_type_missing = pd.concat([is_missing(final_year_df[c]) for c in TYPE_COLUMNS], axis=1).all(axis=1)
add("2016-2025 rows with all five vehicle type fields missing/default", int(final_all_type_missing.sum()))

for year in years:
    year_df = df[df["year"] == year]
    dates = year_df["crash_date"].dropna()
    first_date = dates.min().date().isoformat() if len(dates) else "none"
    last_date = dates.max().date().isoformat() if len(dates) else "none"
    partial = bool(len(dates) and (first_date != f"{year}-01-01" or last_date != f"{year}-12-31"))
    add(f"{year}: all crash rows", len(year_df))
    all_type_fields_missing = pd.concat([is_missing(year_df[c]) for c in TYPE_COLUMNS], axis=1).all(axis=1)
    add(f"{year}: rows with all five vehicle type fields missing/default", int(all_type_fields_missing.sum()))
    add(f"{year}: first and last crash_date", f"{first_date} through {last_date}")
    add(f"{year}: partial calendar year based on observed dates", str(partial).lower())
    add(f"{year}: truck population rows", int(year_df["_truck_match"].sum()))
    year_nonpickup = year_df[year_df["_nonpickup_match"]]
    add(f"{year}: non-pickup truck population rows", len(year_nonpickup))
    killed_missing = is_missing(year_df["number_of_persons_killed"])
    add(f"{year}: number_of_persons_killed missing rows", int(killed_missing.sum()))
    add(f"{year}: number_of_persons_killed missing share", f"{killed_missing.mean():.6f}" if len(year_df) else "NA")
    year_trucks = year_df[year_df["_truck_match"]]
    truck_killed_missing = is_missing(year_trucks["number_of_persons_killed"])
    add(f"{year}: truck population rows with number_of_persons_killed missing", int(truck_killed_missing.sum()))
    nonpickup_killed_missing = is_missing(year_nonpickup["number_of_persons_killed"])
    add(f"{year}: non-pickup truck population rows with number_of_persons_killed missing", int(nonpickup_killed_missing.sum()))
    for column in TYPE_COLUMNS:
        missing = is_missing(year_df[column])
        add(f"{year}: {column} missing/default rows", int(missing.sum()))
        add(f"{year}: {column} missing/default share", f"{missing.mean():.6f}" if len(year_df) else "NA")
        values = year_df[column].astype("string").str.strip()
        generic = values.str.upper().eq("OTHER").fillna(False)
        add(f"{year}: {column} generic OTHER default/catchall rows", int(generic.sum()))
        matches = values[values.str.contains("TRUCK", case=False, regex=False, na=False)]
        for value, count in matches.value_counts().sort_index().items():
            add(f"{year}: {column} selected truck-code value {value!r} rows", int(count))
        nonpickup_values = values[values.str.contains("TRUCK", case=False, regex=False, na=False) & ~values.str.contains(r"\bPICK(?:[\s-]*UP)?[\s-]*TRUCK\b", case=False, regex=True, na=False)]
        for value, count in nonpickup_values.value_counts().sort_index().items():
            add(f"{year}: {column} selected non-pickup truck-code value {value!r} rows", int(count))

for column in ["number_of_persons_killed", *TYPE_COLUMNS]:
    missing = is_missing(df[column])
    add(f"all years: {column} missing/default rows", int(missing.sum()))
    add(f"all years: {column} missing/default share", f"{missing.mean():.6f}" if len(df) else "NA")

for column in TYPE_COLUMNS:
    values = df[column].astype("string").str.strip()
    generic = values.str.upper().eq("OTHER").fillna(False)
    add(f"all years: {column} generic OTHER default/catchall rows", int(generic.sum()))
    add(f"all years: {column} distinct selected truck-code values", ", ".join(sorted(values[values.str.contains("TRUCK", case=False, regex=False, na=False)].dropna().unique())))

for index, plan_id in enumerate((1, 2, 3), start=1):
    pd.DataFrame(facts, columns=["fact", "value"]).to_csv(OUT / f"check_{plan_id}.csv", index=False)
