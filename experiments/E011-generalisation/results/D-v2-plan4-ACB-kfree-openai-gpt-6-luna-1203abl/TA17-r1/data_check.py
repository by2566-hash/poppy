import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
PARQUET = ROOT / "data" / "crashes.parquet"


def fetch(columns):
    return duckdb.connect().execute(
        f"SELECT {', '.join(columns)} FROM read_parquet(?)", [str(PARQUET)]
    ).fetchdf()


def is_holiday_day(d):
    return (d.month == 1 and d.day == 1) or (d.month == 12 and d.day >= 24)


def write_check(option_id, outcome_columns, both_required=False):
    selected = ["crash_date", *outcome_columns]
    df = fetch(selected)
    facts = []
    valid_dates = df[df["crash_date"].notna()].copy()

    facts.append(("rows_total", len(df)))
    facts.append(("rows_with_missing_crash_date", int(df["crash_date"].isna().sum())))
    for sentinel in ("0001-01-01", "1900-01-01", "1970-01-01"):
        facts.append((f"rows_crash_date_at_sentinel_{sentinel}", int((valid_dates["crash_date"].astype(str) == sentinel).sum())))

    if outcome_columns:
        for col in outcome_columns:
            facts.append((f"rows_with_missing_{col}_among_dated_rows", int(valid_dates[col].isna().sum())))

    valid_dates["year"] = valid_dates["crash_date"].dt.year
    valid_dates["holiday"] = valid_dates["crash_date"].map(is_holiday_day)
    valid_dates["outcomes_known"] = valid_dates[outcome_columns].notna().all(axis=1) if both_required else (
        valid_dates[outcome_columns[0]].notna() if outcome_columns else True
    )

    for year, year_rows in valid_dates.groupby("year", sort=True):
        lo = year_rows["crash_date"].min()
        hi = year_rows["crash_date"].max()
        complete = lo == lo.replace(month=1, day=1) and hi == hi.replace(month=12, day=31)
        prefix = f"year_{int(year)}"
        facts.extend([
            (f"{prefix}_date_min", lo.date().isoformat()),
            (f"{prefix}_date_max", hi.date().isoformat()),
            (f"{prefix}_is_complete_by_date_bounds", str(bool(complete)).lower()),
            (f"{prefix}_rows_all_crashes_with_date", len(year_rows)),
            (f"{prefix}_rows_holiday_all_crashes", int(year_rows["holiday"].sum())),
            (f"{prefix}_rows_other_dates_all_crashes", int((~year_rows["holiday"]).sum())),
        ])
        if outcome_columns:
            pop = year_rows[year_rows["outcomes_known"]]
            facts.extend([
                (f"{prefix}_rows_metric_population", len(pop)),
                (f"{prefix}_rows_holiday_metric_population", int(pop["holiday"].sum())),
                (f"{prefix}_rows_other_dates_metric_population", int((~pop["holiday"]).sum())),
            ])
            for period, subset in (("holiday", year_rows[year_rows["holiday"]]), ("other_dates", year_rows[~year_rows["holiday"]])):
                for col in outcome_columns:
                    facts.append((f"{prefix}_{period}_rows_missing_{col}", int(subset[col].isna().sum())))
            for col in outcome_columns:
                facts.append((f"{prefix}_rows_missing_{col}", int(year_rows[col].isna().sum())))

    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)


write_check(1, [])
write_check(2, ["number_of_persons_injured"])
write_check(3, ["number_of_persons_injured", "number_of_persons_killed"], both_required=True)
