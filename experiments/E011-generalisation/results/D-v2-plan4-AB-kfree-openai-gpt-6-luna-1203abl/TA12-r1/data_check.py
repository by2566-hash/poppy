from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)

con = duckdb.connect()

for option_id in (1, 2):
    facts = []

    def record(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    # The two outcome columns and crash_date are the only columns in either plan.
    base = con.execute(
        """
        SELECT crash_date,
               number_of_persons_injured,
               number_of_persons_killed
        FROM read_parquet(?)
        """,
        [str(DATA)],
    ).df()
    base["year"] = pd.to_datetime(base["crash_date"]).dt.year

    record("source_rows", len(base))
    record("crash_date_missing_rows", int(base["crash_date"].isna().sum()))
    record(
        "crash_date_default_sentinel_rows",
        int(base["crash_date"].astype(str).isin(["1900-01-01", "1970-01-01", "0001-01-01"]).sum()),
    )
    years = sorted(int(y) for y in base["year"].dropna().unique())
    record("years_in_file", ",".join(map(str, years)))

    for year in years:
        year_rows = base[base["year"] == year]
        complete = year_rows[
            year_rows["number_of_persons_injured"].notna()
            & year_rows["number_of_persons_killed"].notna()
        ]
        record(f"{year}_source_rows", len(year_rows))
        record(f"{year}_eligible_complete_outcome_rows", len(complete))
        record(
            f"{year}_injured_count_missing_rows",
            int(year_rows["number_of_persons_injured"].isna().sum()),
        )
        record(
            f"{year}_killed_count_missing_rows",
            int(year_rows["number_of_persons_killed"].isna().sum()),
        )
        start = pd.Timestamp(year=year, month=1, day=1)
        end = pd.Timestamp(year=year, month=12, day=31)
        dates = pd.to_datetime(year_rows["crash_date"])
        if dates.empty:
            coverage = "no dated rows"
        else:
            coverage = f"{dates.min().date()} through {dates.max().date()}"
        partial = bool(dates.empty or dates.min() > start or dates.max() < end)
        record(f"{year}_date_coverage", coverage)
        record(f"{year}_partial_calendar_year", str(partial).lower())
        if option_id == 1:
            record(
                f"{year}_negative_injured_count_rows",
                int((year_rows["number_of_persons_injured"] < 0).sum()),
            )
            record(
                f"{year}_negative_killed_count_rows",
                int((year_rows["number_of_persons_killed"] < 0).sum()),
            )

    record(
        "eligible_complete_outcome_rows",
        int(
            (
                base["number_of_persons_injured"].notna()
                & base["number_of_persons_killed"].notna()
                & base["crash_date"].notna()
            ).sum()
        ),
    )
    record(
        "injured_count_missing_rows_in_dated_years",
        int(base.loc[base["year"].notna(), "number_of_persons_injured"].isna().sum()),
    )
    record(
        "killed_count_missing_rows_in_dated_years",
        int(base.loc[base["year"].notna(), "number_of_persons_killed"].isna().sum()),
    )
    record(
        "dropped_missing_outcome_rows_in_dated_years",
        int(
            (
                base["year"].notna()
                & (
                    base["number_of_persons_injured"].isna()
                    | base["number_of_persons_killed"].isna()
                )
            ).sum()
        ),
    )
    record(
        "outcome_zero_default_policy",
        "zero is a meaningful observed count, not a missing/default value; no outcome value frequencies were checked",
    )
    record(
        "outcome_impossible_value_policy",
        "integer casualty counts below zero are impossible; checked only for option 1 because option 2 sums these fields and its check is restricted to missingness",
    )
    pd.DataFrame(facts).to_csv(OUT / f"check_{option_id}.csv", index=False)

con.close()
