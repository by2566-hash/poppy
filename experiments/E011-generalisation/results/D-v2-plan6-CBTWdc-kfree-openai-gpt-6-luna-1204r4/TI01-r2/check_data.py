import json
import re
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
YEARS = range(2013, 2026)
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
CHECK_COLS = TYPE_COLS
UNKNOWN = re.compile(r"^(UNKNOWN|UNSPECIFIED|UNREPORTED|NOT REPORTED|N/?A|NONE|NULL|0|-)\s*$", re.I)
TAXI = re.compile(r"TAXI", re.I)
PRIVATE_CAR_LABELS = {
    "PASSENGER VEHICLE", "SEDAN", "2 DR SEDAN", "4 DR SEDAN", "COUPE", "HATCHBACK",
    "STATION WAGON", "SPORT UTILITY / STATION WAGON", "STATION WAGON/SPORT UTILITY VEHICLE",
    "SUV", "SUV /", "SW/SUV",
}


def missing_or_default(value):
    if value is None or pd.isna(value):
        return True
    text = str(value).strip()
    return not text or bool(UNKNOWN.fullmatch(text))


def selected(value):
    if value is None or pd.isna(value):
        return None
    text = str(value).strip()
    groups = []
    if TAXI.search(text):
        groups.append("taxi")
    if re.sub(r"\s+", " ", text.upper()) in PRIVATE_CAR_LABELS:
        groups.append("private_car")
    return groups


def main():
    con = duckdb.connect()
    crash_date_missing_all = con.execute(
        f"SELECT COUNT(*) FROM read_parquet('{DATA.as_posix()}') WHERE crash_date IS NULL"
    ).fetchone()[0]
    df = con.execute(
        "SELECT crash_date, number_of_persons_injured, number_of_persons_killed, "
        + ", ".join(CHECK_COLS)
        + f" FROM read_parquet('{DATA.as_posix()}') WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
    ).df()
    df["year"] = pd.to_datetime(df["crash_date"]).dt.year
    for option_id in (1, 2):
        facts = []

        def add(fact, value):
            facts.append({"fact": fact, "value": str(value)})

        add("rows_all_crashes_in_plan_years", len(df))
        add("crash_date_missing_before_year_filter_all_file", int(crash_date_missing_all))
        add("date_coverage_by_year", "; ".join(
            f"{year}: {int((df.year == year).sum())} rows, "
            f"{df.loc[df.year == year, 'crash_date'].min().date() if (df.year == year).any() else 'no rows'} to "
            f"{df.loc[df.year == year, 'crash_date'].max().date() if (df.year == year).any() else 'no rows'}"
            for year in YEARS
        ))

        for col in CHECK_COLS:
            missing = df[col].map(missing_or_default)
            add(f"{col}_missing_or_default_total", int(missing.sum()))
            for year in YEARS:
                sub = df[df.year == year]
                miss_n = int(sub[col].map(missing_or_default).sum())
                share = miss_n / len(sub) if len(sub) else float("nan")
                add(f"{col}_missing_or_default_{year}", f"{miss_n}/{len(sub)} ({share:.6%})")
                values = {}
                for row_index, raw in sub[col].dropna().astype(str).items():
                    groups = selected(raw)
                    if groups:
                        normalized = raw.strip().upper()
                        values.setdefault(normalized, set()).add(row_index)
                add(f"{col}_selected_values_{year}", json.dumps(
                    {label: len(rows) for label, rows in values.items()}, sort_keys=True
                ))

        # A crash is classifiable once either requested class is present in any of its five type slots.
        has_taxi = pd.Series(False, index=df.index)
        has_car = pd.Series(False, index=df.index)
        for col in TYPE_COLS:
            labels = df[col].map(selected)
            has_taxi |= labels.map(lambda groups: groups is not None and "taxi" in groups)
            has_car |= labels.map(lambda groups: groups is not None and "private_car" in groups)
        add("classifiable_crash_rows_union", int((has_taxi | has_car).sum()))
        add("rows_in_both_taxi_and_private_car_groups", int((has_taxi & has_car).sum()))
        for year in YEARS:
            mask = df.year == year
            add(f"classifiable_crash_rows_union_{year}", int(((has_taxi | has_car) & mask).sum()))
            add(f"taxi_group_crash_rows_{year}", int((has_taxi & mask).sum()))
            add(f"private_car_group_crash_rows_{year}", int((has_car & mask).sum()))

        # These are only missingness counts; no injury or death outcome values or sums are inspected.
        if option_id == 1:
            outcome_cols = ["number_of_persons_injured", "number_of_persons_killed"]
        else:
            outcome_cols = ["number_of_persons_killed"]
        for col in outcome_cols:
            add(f"{col}_missing_in_classifiable_population", int(df.loc[has_taxi | has_car, col].isna().sum()))
            add(f"{col}_missing_in_taxi_group", int(df.loc[has_taxi, col].isna().sum()))
            add(f"{col}_missing_in_private_car_group", int(df.loc[has_car, col].isna().sum()))

        pd.DataFrame(facts, columns=["fact", "value"]).to_csv(OUT / f"check_{option_id}.csv", index=False)


if __name__ == "__main__":
    main()
