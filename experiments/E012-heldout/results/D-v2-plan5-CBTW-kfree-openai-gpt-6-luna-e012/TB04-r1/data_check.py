from datetime import date, timedelta
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"


def first_sunday_november(year):
    nov1 = date(year, 11, 1)
    return nov1 + timedelta(days=(6 - nov1.weekday()) % 7)


con = duckdb.connect()
summary = con.execute(
    "SELECT min(crash_date), max(crash_date), "
    "count(*) FILTER (WHERE crash_date IS NULL) "
    "FROM read_parquet(?)",
    [str(PARQUET)],
).fetchone()
first_date, last_date, null_dates = summary
if first_date is None:
    raise RuntimeError("No non-missing crash_date values in the file")

included = []
for year in range(first_date.year, last_date.year + 1):
    transition = first_sunday_november(year)
    pre_start = transition - timedelta(days=28)
    pre_end = transition - timedelta(days=1)
    post_start = transition + timedelta(days=1)
    post_end = transition + timedelta(days=28)
    if pre_start >= first_date and post_end <= last_date:
        included.append(
            {
                "year": year,
                "transition": transition,
                "pre_start": pre_start,
                "pre_end": pre_end,
                "post_start": post_start,
                "post_end": post_end,
            }
        )

facts = []


def add(fact, value):
    facts.append({"fact": fact, "value": value})


add("file date coverage (min to max non-NULL crash_date)", f"{first_date} to {last_date}")
add("rows with NULL crash_date in file (year cannot be assigned)", int(null_dates))
add(
    "non-NULL crash_date values that are impossible",
    "0 possible: parquet DATE type only permits valid dates",
)
add(
    "known default-date values in file",
    "counts checked for 1900-01-01, 1970-01-01, 9999-12-31 in candidate years below",
)

if not included:
    add("included complete-window years", "none; no year has both windows within observed file date coverage")
else:
    start = date(included[0]["year"], 1, 1)
    end = date(included[-1]["year"], 12, 31)
    # Read only the planned column and complete calendar years in the plans.
    dates = con.execute(
        "SELECT crash_date FROM read_parquet(?) "
        "WHERE crash_date >= ? AND crash_date <= ? ORDER BY crash_date",
        [str(PARQUET), start, end],
    ).df()["crash_date"]
    dates = pd.to_datetime(dates).dt.date
    add("included complete-window years", ", ".join(str(x["year"]) for x in included))
    add(
        "partial years at file boundaries",
        f"{first_date.year} begins at {first_date}; {last_date.year} ends at {last_date}; "
        "any boundary year lacking either full comparison window is excluded",
    )
    for year_info in included:
        year = year_info["year"]
        annual = dates[dates.map(lambda x: x.year == year)]
        defaults = sum(annual.eq(date(yr, mo, day)).sum() for yr, mo, day in [(1900, 1, 1), (1970, 1, 1), (9999, 12, 31)])
        add(f"year {year}: rows in full calendar year before date-window filter", int(len(annual)))
        add(f"year {year}: crash_date missing-share before filter", "0% among rows with an assignable year; NULL dates are unassignable and counted at file level above")
        add(f"year {year}: known default dates (1900-01-01, 1970-01-01, 9999-12-31)", int(defaults))
        transition = year_info["transition"]
        for phase, lo, hi in [
            ("pre", year_info["pre_start"], year_info["pre_end"]),
            ("post", year_info["post_start"], year_info["post_end"]),
        ]:
            subset = dates[(dates >= lo) & (dates <= hi)]
            day_counts = subset.value_counts()
            zero_days = 28 - int(day_counts.shape[0])
            add(f"year {year}: {phase} window date range", f"{lo} to {hi} (28 expected calendar dates)")
            add(f"year {year}: {phase} phase selected/grouped value (crash rows)", int(len(subset)))
            add(f"year {year}: {phase} window dates with zero recorded crash rows", zero_days)
            add(f"year {year}: {phase} window crash_date missing/default share", "0% missing; known default dates are counted above")

con.close()

for plan_id in (1, 2):
    pd.DataFrame(facts).to_csv(OUT / f"check_{plan_id}.csv", index=False)
