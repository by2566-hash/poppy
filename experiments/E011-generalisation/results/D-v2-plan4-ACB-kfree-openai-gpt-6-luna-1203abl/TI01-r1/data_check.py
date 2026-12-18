import duckdb
import pandas as pd

con = duckdb.connect()
path = "data/crashes.parquet"
vehicle_cols = [f"vehicle_type_code{i}" for i in range(1, 6)]
columns = ["crash_date", "number_of_persons_injured", *vehicle_cols]
select = ", ".join(f'"{column}"' for column in columns)
df = con.execute(
    f"SELECT {select} FROM read_parquet('{path}') "
    "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
).df()
df["year"] = pd.to_datetime(df["crash_date"]).dt.year

def normalized(series):
    return series.astype("string").str.strip().str.upper()

codes = {column: normalized(df[column]) for column in vehicle_cols}
missing_tokens = {"", "UNKNOWN", "UNSPECIFIED", "NOT ENTERED", "N/A", "NA", "NONE", "NULL", "UNK", "UNKN", "UNKOWN", "UKNOWN"}
taxi = pd.concat([codes[c].eq("TAXI").fillna(False) for c in vehicle_cols], axis=1).any(axis=1)
car_types = {"PASSENGER VEHICLE", "SEDAN", "STATION WAGON/SPORT UTILITY VEHICLE", "CONVERTIBLE"}
car = pd.concat([codes[c].isin(car_types).fillna(False) for c in vehicle_cols], axis=1).any(axis=1)
injury_missing = df["number_of_persons_injured"].isna()
facts = []

def add(fact, value):
    facts.append({"fact": fact, "value": str(value)})

add("plan_years_row_count_2013_2025", len(df))
for year in range(2013, 2026):
    rows = df["year"].eq(year)
    add(f"rows_in_plan_year_{year}", int(rows.sum()))
    dates = pd.to_datetime(df.loc[rows, "crash_date"])
    first = dates.min().date().isoformat() if len(dates) else "none"
    last = dates.max().date().isoformat() if len(dates) else "none"
    partial = (first != f"{year}-01-01" or last != f"{year}-12-31") if len(dates) else True
    add(f"date_coverage_{year}", f"first={first}; last={last}; partial_calendar_year={str(partial).lower()}")
    add(f"injury_value_missing_rows_in_year_{year}_before_outcome_filter", int((rows & injury_missing).sum()))
    for group, member in [("taxi", taxi), ("passenger_vehicle", car)]:
        group_rows = rows & member
        valid_outcome = group_rows & ~injury_missing
        add(f"{group}_crash_rows_in_year_{year}", int(group_rows.sum()))
        add(f"{group}_rows_with_missing_injury_value_in_year_{year}", int((group_rows & injury_missing).sum()))
        add(f"{group}_eligible_rows_with_known_injury_value_in_year_{year}", int(valid_outcome.sum()))

for column in vehicle_cols:
    vals = codes[column]
    missing = vals.isna() | vals.isin(missing_tokens) | vals.str.contains(r"UNKNOWN|UNKOWN|UKNOWN", na=False)
    add(f"{column}_missing_or_unknown_rows_in_plan_years", int(missing.sum()))
    add(f"{column}_OTHER_rows_in_plan_years", int(vals.eq("OTHER").fillna(False).sum()))
    add(f"{column}_exact_taxi_rows_in_plan_years", int(vals.eq("TAXI").fillna(False).sum()))
    add(f"{column}_recorded_passenger_car_type_rows_in_plan_years", int(vals.isin(car_types).fillna(False).sum()))
    for year in range(2013, 2026):
        rows = df["year"].eq(year)
        add(f"{column}_missing_or_unknown_rows_in_{year}", int((rows & missing).sum()))
        add(f"{column}_OTHER_rows_in_{year}", int((rows & vals.eq("OTHER").fillna(False)).sum()))

add("crash_rows_with_no_recorded_taxi_or_passenger_vehicle_code_in_plan_years", int((~taxi & ~car).sum()))
add("crash_rows_in_both_vehicle_groups_in_plan_years", int((taxi & car).sum()))
add("number_of_persons_injured_missing_rows_in_plan_years_before_outcome_filter", int(injury_missing.sum()))

pd.DataFrame(facts).to_csv("out/check_1.csv", index=False)
pd.DataFrame(facts).to_csv("out/check_2.csv", index=False)
