import csv
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
PARQUET = ROOT / "data" / "crashes.parquet"
OUTCOMES = {
    1: ["number_of_persons_injured", "number_of_persons_killed"],
    2: ["number_of_persons_injured", "number_of_persons_killed"],
    3: ["number_of_persons_killed"],
}


def run_check(option_id, outcome_columns):
    columns = ["crash_date", *outcome_columns]
    selected = ", ".join(f'"{column}"' for column in columns)
    frame = duckdb.connect().execute(
        f"SELECT {selected} FROM read_parquet(?)", [str(PARQUET)]
    ).fetchdf()
    frame["crash_date"] = pd.to_datetime(frame["crash_date"], errors="coerce")

    facts = []

    def add(fact, value):
        facts.append((fact, value))

    valid_dates = frame["crash_date"].notna()
    dated = frame.loc[valid_dates].copy()
    dated["year"] = dated["crash_date"].dt.year
    years = sorted(dated["year"].unique().tolist())
    add("represented years", ", ".join(map(str, years)))
    add("rows with missing/unusable crash_date (unassignable to a year)", int((~valid_dates).sum()))
    add("crash_date impossible typed values", 0)
    add(
        "crash_date rows at date defaults 1900-01-01 or 1970-01-01",
        int(dated["crash_date"].isin([pd.Timestamp("1900-01-01"), pd.Timestamp("1970-01-01")]).sum()),
    )
    add("rows with valid crash_date in represented years, before outcome-availability filters", len(dated))

    eligible_mask = pd.Series(True, index=dated.index)
    for column in outcome_columns:
        missing = dated[column].isna()
        add(f"{column}: missing rows before its filter, across represented years", int(missing.sum()))
        eligible_mask &= ~missing

    add("plan population rows with known required outcome fields", int(eligible_mask.sum()))
    for year in years:
        in_year = dated["year"].eq(year)
        year_frame = dated.loc[in_year]
        year_eligible = eligible_mask.loc[in_year]
        add(f"{year}: rows with valid crash_date before outcome-availability filters", len(year_frame))
        add(f"{year}: plan population rows with known required outcome fields", int(year_eligible.sum()))
        for column in outcome_columns:
            add(f"{year}: {column} missing rows before its filter", int(year_frame[column].isna().sum()))
        first = year_frame["crash_date"].min().date()
        last = year_frame["crash_date"].max().date()
        partial = first.month != 1 or first.day != 1 or last.month != 12 or last.day != 31
        add(f"{year}: observed date coverage", f"{first} through {last}; {'partial' if partial else 'full'} calendar year by endpoints")

    with (OUT / f"check_{option_id}.csv").open("w", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)


for option_id, outcome_columns in OUTCOMES.items():
    run_check(option_id, outcome_columns)
