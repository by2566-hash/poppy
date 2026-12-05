from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"

con = duckdb.connect()
dates = con.execute(
    """
    SELECT crash_date,
           number_of_persons_injured,
           number_of_persons_killed
    FROM read_parquet(?)
    """,
    [str(PARQUET)],
).df()
dates["crash_date"] = pd.to_datetime(dates["crash_date"], errors="coerce")

valid_dates = dates.loc[dates["crash_date"].notna()].copy()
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

base_facts = [
    ("file_rows", len(dates)),
    ("crash_date_missing_rows_filewide", int(dates["crash_date"].isna().sum())),
    (
        "crash_date_default_1900_01_01_rows_filewide",
        int((dates["crash_date"] == pd.Timestamp("1900-01-01")).sum()),
    ),
    (
        "crash_date_out_of_plausible_range_rows_filewide_before_1900_or_after_2026",
        int(
            (
                dates["crash_date"].notna()
                & (
                    (dates["crash_date"] < pd.Timestamp("1900-01-01"))
                    | (dates["crash_date"] > pd.Timestamp("2026-12-31"))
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
]
for _, row in year_stats.iterrows():
    yr = int(row["year"])
    base_facts.extend(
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

eligible = valid_dates.loc[valid_dates["year"].isin(complete_years)].copy()
both_observed = eligible.loc[
    eligible["number_of_persons_injured"].notna()
    & eligible["number_of_persons_killed"].notna()
]
for fact, value in [
    ("complete_years_base_crash_rows_with_valid_date", len(eligible)),
    (
        "complete_years_rows_number_of_persons_injured_missing",
        int(eligible["number_of_persons_injured"].isna().sum()),
    ),
    (
        "complete_years_rows_number_of_persons_killed_missing",
        int(eligible["number_of_persons_killed"].isna().sum()),
    ),
    (
        "complete_years_rows_missing_either_persons_injured_or_killed",
        int(
            (
                eligible["number_of_persons_injured"].isna()
                | eligible["number_of_persons_killed"].isna()
            ).sum()
        ),
    ),
    ("complete_years_rows_with_both_person_counts_observed", len(both_observed)),
]:
    base_facts.append((fact, value))

for _, row in year_stats.iterrows():
    yr = int(row["year"])
    if yr not in complete_years:
        continue
    year_rows = eligible.loc[eligible["year"] == yr]
    base_facts.extend(
        [
            (f"year_{yr}_rows_missing_persons_injured", int(year_rows["number_of_persons_injured"].isna().sum())),
            (f"year_{yr}_rows_missing_persons_killed", int(year_rows["number_of_persons_killed"].isna().sum())),
            (
                f"year_{yr}_rows_missing_either_person_count",
                int(
                    (
                        year_rows["number_of_persons_injured"].isna()
                        | year_rows["number_of_persons_killed"].isna()
                    ).sum()
                ),
            ),
            (f"year_{yr}_rows_with_both_person_counts_observed", int(len(year_rows) - (
                year_rows["number_of_persons_injured"].isna()
                | year_rows["number_of_persons_killed"].isna()
            ).sum())),
        ]
    )

for plan_id in (1, 2):
    pd.DataFrame(base_facts, columns=["fact", "value"]).to_csv(
        OUT / f"check_{plan_id}.csv", index=False
    )

print(f"Complete years by observed bounds: {complete_years}")
print(f"Facts written; usable complete-year crash rows: {len(eligible)}")
