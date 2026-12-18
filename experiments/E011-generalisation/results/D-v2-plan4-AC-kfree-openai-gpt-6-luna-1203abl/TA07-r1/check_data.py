from pathlib import Path

import duckdb
import pandas as pd


DATA = Path("data/crashes.parquet")
OUT = Path("out")

rows = duckdb.sql(
    """
    SELECT crash_date, crash_time,
           number_of_persons_injured, number_of_persons_killed
    FROM read_parquet(?)
    """,
    params=[str(DATA)],
).df()

dates = pd.to_datetime(rows["crash_date"], errors="coerce")
valid_date = dates.notna()
years = sorted(dates.loc[valid_date].dt.year.unique().tolist())
facts = []


def add(fact, value):
    facts.append({"fact": fact, "value": str(value)})


add("source_rows_total", len(rows))
add("crash_date_missing_rows_all_source", int((~valid_date).sum()))
add("crash_date_invalid_or_impossible_values", "not representable in DATE type; NULL counted above")
add("crash_time_invalid_or_impossible_values", "not representable in TIME type; NULL counted below")

for year in years:
    year_mask = valid_date & dates.dt.year.eq(year)
    year_rows = rows.loc[year_mask]
    year_dates = dates.loc[year_mask]
    first_date = year_dates.min().date()
    last_date = year_dates.max().date()
    complete = first_date == pd.Timestamp(year, 1, 1).date() and last_date == pd.Timestamp(year, 12, 31).date()

    times = year_rows["crash_time"]
    valid_time = times.notna()
    weekday = dates.loc[year_mask].dt.dayofweek.lt(5)
    rush = (
        ((times >= pd.to_datetime("07:00:00").time()) & (times < pd.to_datetime("10:00:00").time()))
        | ((times >= pd.to_datetime("16:00:00").time()) & (times < pd.to_datetime("19:00:00").time()))
    )
    candidate = weekday & valid_time & rush

    add(f"source_rows_{year}", len(year_rows))
    add(f"weekday_rush_candidate_rows_{year}", int(candidate.sum()))
    add(f"crash_date_coverage_{year}", f"{first_date} through {last_date}; {'complete calendar-year boundary coverage' if complete else 'PARTIAL calendar year'}")
    add(f"crash_time_missing_rows_{year}_before_time_filter", int((~valid_time).sum()))
    add(f"crash_time_midnight_rows_{year}_before_time_filter", int((times == pd.to_datetime("00:00:00").time()).sum()))
    for column in ("number_of_persons_injured", "number_of_persons_killed"):
        add(f"{column}_missing_rows_{year}_among_weekday_rush_candidates", int(year_rows.loc[candidate, column].isna().sum()))

add("filter_definition", "weekdays (Monday-Friday); rush windows 07:00 inclusive-10:00 exclusive and 16:00 inclusive-19:00 exclusive")
add("candidate_population_definition", "rows with a valid crash_date on a weekday and a valid crash_time in either rush window, before completeness filtering on outcomes")
add("outcome_value_piled_up_check", "not performed in data check; injury/death columns checked only for missingness")

for plan_id in (1, 2):
    pd.DataFrame(facts).to_csv(OUT / f"check_{plan_id}.csv", index=False)
