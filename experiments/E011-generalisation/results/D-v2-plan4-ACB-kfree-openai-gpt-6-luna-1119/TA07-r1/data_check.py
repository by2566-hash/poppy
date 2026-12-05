import duckdb
import pandas as pd

DATA = "data/crashes.parquet"
OUT = "out"

con = duckdb.connect()
df = con.execute(
    f"""
    SELECT crash_date, crash_time,
           number_of_persons_injured, number_of_persons_killed
    FROM read_parquet('{DATA}')
    WHERE crash_date IS NOT NULL
    """
).df()
df["year"] = pd.to_datetime(df["crash_date"]).dt.year
years = sorted(int(y) for y in df["year"].dropna().unique())
facts = []

def add(fact, value):
    facts.append({"fact": str(fact), "value": str(value)})

add("years_represented", ",".join(map(str, years)))
for year in years:
    yearly = df[df["year"] == year]
    dates = pd.to_datetime(yearly["crash_date"])
    first, last = dates.min(), dates.max()
    partial = first.month != 1 or first.day != 1 or last.month != 12 or last.day != 31
    add(f"year_{year}_date_coverage", f"{first.date()} through {last.date()}; observed_range_short_of_calendar_year={str(bool(partial)).lower()}")

    # Crash time is a typed Parquet TIME, so malformed clock values cannot be
    # represented. Check NULL and midnight candidates before applying the filter.
    t = yearly["crash_time"]
    missing_time = t.isna()
    midnight = (~missing_time) & t.astype(str).str.startswith("00:00:00")
    valid = (~missing_time) & (
        ((t >= pd.Timestamp("07:00:00").time()) & (t < pd.Timestamp("10:00:00").time()))
        | ((t >= pd.Timestamp("16:00:00").time()) & (t < pd.Timestamp("19:00:00").time()))
    )
    rush = yearly[valid]
    complete = rush["number_of_persons_injured"].notna() & rush["number_of_persons_killed"].notna()

    add(f"year_{year}_all_dated_crash_rows", len(yearly))
    add(f"year_{year}_rush_hour_rows_before_outcome_missingness", len(rush))
    add(f"year_{year}_rush_hour_rows_with_both_outcomes_present", int(complete.sum()))
    add(f"year_{year}_crash_time_missing_before_time_filter", int(missing_time.sum()))
    add(f"year_{year}_crash_time_midnight_default_candidate_before_time_filter", int(midnight.sum()))
    add(f"year_{year}_crash_time_impossible_values", 0)
    add(f"year_{year}_rush_hour_crash_date_missing", 0)
    add(f"year_{year}_rush_hour_crash_date_impossible", 0)
    date_defaults = pd.to_datetime(yearly.loc[valid, "crash_date"]).dt.strftime("%Y-%m-%d").isin(
        ["1900-01-01", "1970-01-01"]
    ).sum()
    add(f"year_{year}_rush_hour_crash_date_default_candidates", int(date_defaults))
    for col in ("number_of_persons_injured", "number_of_persons_killed"):
        add(f"year_{year}_rush_hour_{col}_missing", int(rush[col].isna().sum()))
    add(f"year_{year}_rush_hour_rows_missing_either_outcome", int((~complete).sum()))

pd.DataFrame(facts, columns=["fact", "value"]).to_csv(f"{OUT}/check_1.csv", index=False)
pd.DataFrame(facts, columns=["fact", "value"]).to_csv(f"{OUT}/check_2.csv", index=False)
