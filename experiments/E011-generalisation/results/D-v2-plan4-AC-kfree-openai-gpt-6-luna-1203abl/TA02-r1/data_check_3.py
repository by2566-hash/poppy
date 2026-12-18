from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"

con = duckdb.connect()
data = con.execute(
    """
    SELECT crash_date, number_of_persons_killed
    FROM read_parquet(?)
    """,
    [str(PARQUET)],
).df()
data["crash_date"] = pd.to_datetime(data["crash_date"], errors="coerce")
valid_dates = data.loc[data["crash_date"].notna()].copy()
valid_dates["year"] = valid_dates["crash_date"].dt.year
year_stats = (
    valid_dates.groupby("year")["crash_date"]
    .agg(rows="size", first_date="min", last_date="max")
    .reset_index()
)
year_stats["complete_by_observed_bounds"] = (
    (year_stats["first_date"].dt.month == 1)
    & (year_stats["first_date"].dt.day == 1)
    & (year_stats["last_date"].dt.month == 12)
    & (year_stats["last_date"].dt.day == 31)
)
complete_years = year_stats.loc[
    year_stats["complete_by_observed_bounds"], "year"
].astype(int).tolist()
eligible = valid_dates.loc[valid_dates["year"].isin(complete_years)]

facts = [
    ("file_rows", len(data)),
    ("crash_date_missing_rows_filewide", int(data["crash_date"].isna().sum())),
    (
        "crash_date_default_1900_01_01_rows_filewide",
        int((data["crash_date"] == pd.Timestamp("1900-01-01")).sum()),
    ),
    (
        "crash_date_out_of_plausible_range_rows_filewide_before_1900_or_after_2026",
        int(
            (
                data["crash_date"].notna()
                & (
                    (data["crash_date"] < pd.Timestamp("1900-01-01"))
                    | (data["crash_date"] > pd.Timestamp("2026-12-31"))
                )
            ).sum()
        ),
    ),
    (
        "observed_valid_crash_date_min",
        str(valid_dates["crash_date"].min().date()) if len(valid_dates) else "none",
    ),
    (
        "observed_valid_crash_date_max",
        str(valid_dates["crash_date"].max().date()) if len(valid_dates) else "none",
    ),
    (
        "complete_calendar_years_by_observed_first_last_dates",
        ",".join(map(str, complete_years)) if complete_years else "none",
    ),
    ("complete_years_base_crash_rows_with_valid_date", len(eligible)),
    (
        "complete_years_rows_number_of_persons_killed_missing",
        int(eligible["number_of_persons_killed"].isna().sum()),
    ),
    (
        "complete_years_rows_with_persons_killed_observed",
        int(eligible["number_of_persons_killed"].notna().sum()),
    ),
]
for _, row in year_stats.iterrows():
    yr = int(row["year"])
    facts.extend(
        [
            (f"year_{yr}_valid_date_rows", int(row["rows"])),
            (f"year_{yr}_observed_first_date", str(row["first_date"].date())),
            (f"year_{yr}_observed_last_date", str(row["last_date"].date())),
            (
                f"year_{yr}_partial_by_observed_bounds",
                str(not bool(row["complete_by_observed_bounds"])).lower(),
            ),
        ]
    )
    if yr in complete_years:
        year_rows = eligible.loc[eligible["year"] == yr]
        facts.extend(
            [
                (
                    f"year_{yr}_rows_persons_killed_missing",
                    int(year_rows["number_of_persons_killed"].isna().sum()),
                ),
                (
                    f"year_{yr}_rows_persons_killed_observed",
                    int(year_rows["number_of_persons_killed"].notna().sum()),
                ),
            ]
        )

pd.DataFrame(facts, columns=["fact", "value"]).to_csv(
    OUT / "check_3.csv", index=False
)
print(f"Complete years by observed bounds: {complete_years}")
print(f"Facts written; eligible complete-year crash rows: {len(eligible)}")
