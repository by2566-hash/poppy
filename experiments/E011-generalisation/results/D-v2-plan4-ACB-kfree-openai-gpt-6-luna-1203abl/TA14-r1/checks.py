import duckdb
import pandas as pd


con = duckdb.connect()
codes = [f"vehicle_type_code{i}" for i in range(1, 6)]
quoted_codes = ", ".join(f'"{name}"' for name in codes)
source = "read_parquet('data/crashes.parquet')"

# These are the only columns read: calendar date, the fatal-crash filter,
# and the vehicle-type fields used for truck identification/classification.
years = con.execute(
    f"SELECT DISTINCT year(crash_date) AS yr FROM {source} "
    "WHERE crash_date IS NOT NULL ORDER BY yr"
).fetchdf()["yr"].tolist()
missing_date_rows = con.execute(
    f"SELECT count(*) FROM {source} WHERE crash_date IS NULL"
).fetchone()[0]

rows = con.execute(
    f"SELECT crash_date, number_of_persons_killed, {quoted_codes} FROM {source} "
    "WHERE crash_date IS NOT NULL"
).fetchdf()
rows["year"] = pd.to_datetime(rows["crash_date"]).dt.year

def normalized(series):
    return series.astype("string").str.strip().str.upper()

def is_unknown(series):
    value = normalized(series)
    return (
        value.isna()
        | value.eq("")
        | value.str.startswith("UNK", na=False)
        | value.isin(["UNSPECIFIED", "NOT KNOWN", "NOT STATED", "N/A", "NA"])
    )

def truck_listed(frame):
    return pd.concat(
        [normalized(frame[name]).str.contains("TRUCK", regex=False, na=False) for name in codes],
        axis=1,
    ).any(axis=1)

for option in (1, 2):
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    add("years_present", ", ".join(str(int(y)) for y in years))
    add("rows_missing_crash_date_excluded_from_year_grouping", missing_date_rows)
    for yr in years:
        yr_rows = rows[rows["year"] == yr]
        add(f"rows_with_date_year_{yr}", len(yr_rows))
        start = pd.Timestamp(yr_rows["crash_date"].min())
        end = pd.Timestamp(yr_rows["crash_date"].max())
        partial = start != pd.Timestamp(year=int(yr), month=1, day=1) or end != pd.Timestamp(year=int(yr), month=12, day=31)
        add(f"date_coverage_{yr}", f"{start.date()} through {end.date()}; {'partial' if partial else 'full calendar year'}")

        killed_raw = yr_rows["number_of_persons_killed"]
        killed_num = pd.to_numeric(killed_raw, errors="coerce")
        add(f"number_of_persons_killed_missing_or_unparseable_year_{yr}", int(killed_num.isna().sum()))
        add(f"number_of_persons_killed_impossible_negative_year_{yr}", int(killed_num.lt(0).sum()))
        fatal = killed_num.ge(1) & killed_num.notna()
        add(f"valid_fatal_filter_rows_year_{yr}", int(fatal.sum()))

        for name in codes:
            missing = is_unknown(yr_rows[name])
            add(f"{name}_missing_unknown_or_default_year_{yr}", int(missing.sum()))
            fatal_rows = yr_rows.loc[fatal]
            add(f"{name}_missing_unknown_or_default_fatal_rows_year_{yr}", int(is_unknown(fatal_rows[name]).sum()))

        fatal_rows = yr_rows.loc[fatal]
        any_classifiable = pd.concat([~is_unknown(fatal_rows[name]) for name in codes], axis=1).any(axis=1)
        any_truck = truck_listed(fatal_rows)
        add(f"option_1_population_truck_listed_fatal_rows_year_{yr}", int(any_truck.sum()))
        add(f"option_2_denominator_fatal_rows_with_classifiable_vehicle_code_year_{yr}", int(any_classifiable.sum()))
        add(f"option_2_fatal_rows_all_vehicle_codes_missing_or_unknown_year_{yr}", int((~any_classifiable).sum()))

    # Aggregate check facts for all years, using the same row definitions.
    killed = pd.to_numeric(rows["number_of_persons_killed"], errors="coerce")
    fatal_all = rows.loc[killed.ge(1) & killed.notna()]
    for name in codes:
        add(f"{name}_missing_unknown_or_default_all_year_rows", int(is_unknown(rows[name]).sum()))
        add(f"{name}_missing_unknown_or_default_fatal_population_rows", int(is_unknown(fatal_all[name]).sum()))
    add("all_rows_with_date_year", len(rows))
    add("fatal_filter_rows_with_valid_value", len(fatal_all))
    add("fatal_filter_missing_or_unparseable_rows", int(killed.isna().sum()))
    add("fatal_filter_impossible_negative_rows", int(killed.lt(0).sum()))
    fatal_classifiable = pd.concat([~is_unknown(fatal_all[name]) for name in codes], axis=1).any(axis=1)
    add("fatal_rows_all_vehicle_codes_missing_or_unknown", int((~fatal_classifiable).sum()))
    add("fatal_rows_with_at_least_one_classifiable_vehicle_code", int(fatal_classifiable.sum()))
    add("fatal_rows_with_truck_listed", int(truck_listed(fatal_all).sum()))

    pd.DataFrame(facts).to_csv(f"out/check_{option}.csv", index=False)
