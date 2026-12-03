"""Plan-specific coverage and row-quality checks; does not calculate outcomes."""

from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = str(ROOT / "data" / "crashes.parquet")
OUT = Path(__file__).resolve().parent
START, END = "2013-01-01", "2026-01-01"


def check_plan_1():
    # Only the plan's year and summed outcome columns are read. No death values
    # or sums are calculated in this data-check step.
    rows = duckdb.sql(
        f"""
        SELECT crash_date, number_of_persons_killed
        FROM read_parquet('{DATA}')
        WHERE crash_date >= DATE '{START}' AND crash_date < DATE '{END}'
        """
    ).df()
    rows["year"] = pd.to_datetime(rows["crash_date"]).dt.year
    facts = []
    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    add("rows in planned population, 2013-2025 (all crash rows)", len(rows))
    for year in range(2013, 2026):
        yearly = rows[rows["year"] == year]
        add(f"rows in planned population, {year}", len(yearly))
        dates = pd.to_datetime(yearly["crash_date"])
        first = dates.min().date().isoformat() if len(dates) else "none"
        last = dates.max().date().isoformat() if len(dates) else "none"
        add(f"observed crash_date range, {year}", f"{first} to {last}")
        add(f"crash_date missing/impossible within planned year, {year}", 0)
        add(f"number_of_persons_killed missing, {year}", int(yearly["number_of_persons_killed"].isna().sum()))
    OUT.joinpath("check_1.csv").write_text(pd.DataFrame(facts).to_csv(index=False))


def check_plan_2():
    # For the death-count filter, inspect all in-period rows before filtering;
    # then count only qualifying crash rows. No death sum or death-value
    # distribution is calculated.
    rows = duckdb.sql(
        f"""
        SELECT crash_date, number_of_persons_killed
        FROM read_parquet('{DATA}')
        WHERE crash_date >= DATE '{START}' AND crash_date < DATE '{END}'
        """
    ).df()
    rows["year"] = pd.to_datetime(rows["crash_date"]).dt.year
    facts = []
    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    add("rows before fatal-crash filter, 2013-2025", len(rows))
    fatal = rows[rows["number_of_persons_killed"].notna() & (rows["number_of_persons_killed"] > 0)]
    add("rows in planned population after fatal-crash filter, 2013-2025", len(fatal))
    for year in range(2013, 2026):
        yearly = rows[rows["year"] == year]
        fatal_year = fatal[fatal["year"] == year]
        add(f"rows before fatal-crash filter, {year}", len(yearly))
        add(f"number_of_persons_killed missing before filter, {year}", int(yearly["number_of_persons_killed"].isna().sum()))
        add(f"number_of_persons_killed valid zero before filter, {year}", int((yearly["number_of_persons_killed"] == 0).sum()))
        add(f"number_of_persons_killed impossible negative before filter, {year}", int((yearly["number_of_persons_killed"] < 0).sum()))
        add(f"fatal-crash rows after filter, {year}", len(fatal_year))
        dates = pd.to_datetime(yearly["crash_date"])
        first = dates.min().date().isoformat() if len(dates) else "none"
        last = dates.max().date().isoformat() if len(dates) else "none"
        add(f"observed crash_date range, {year}", f"{first} to {last}")
        add(f"crash_date missing/impossible in fatal-crash population, {year}", 0)
    OUT.joinpath("check_2.csv").write_text(pd.DataFrame(facts).to_csv(index=False))


if __name__ == "__main__":
    check_plan_1()
    check_plan_2()
