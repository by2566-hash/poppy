import json
import re
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
SUV_RE = re.compile(r"SUV|SPORT\s*UTILITY", re.I)
CAR_RE = re.compile(r"PASSENGER\s*(VEHICLE|CAR)|^PASSENGER$|SEDAN|(?:^|\b)(?:2|4)\s*(?:DR|DOOR)(?:\b|$)|^CAR$", re.I)
UNKNOWN = {"", "UNKNOWN", "UNKN", "UNSPECIFIED", "NOT REPORTED", "N/A", "NA", "NULL", "NONE"}


def is_missing_label(value):
    if value is None or pd.isna(value):
        return True
    return str(value).strip().upper() in UNKNOWN


def is_suv(value):
    return not is_missing_label(value) and bool(SUV_RE.search(str(value).strip()))


def is_car(value):
    return not is_missing_label(value) and bool(CAR_RE.search(str(value).strip()))


def add(facts, fact, value):
    facts.append({"fact": fact, "value": str(value)})


con = duckdb.connect()
vehicle_select = ", ".join(VEHICLE_COLUMNS)
for plan_id, outcome_columns in {
    1: ["number_of_persons_injured", "number_of_persons_killed"],
    2: ["number_of_persons_killed"],
}.items():
    outcomes_select = ", ".join(outcome_columns)
    df = con.execute(
        f"SELECT crash_date, {vehicle_select}, {outcomes_select} FROM read_parquet(?)",
        [str(DATA)],
    ).df()
    df["crash_date"] = pd.to_datetime(df["crash_date"])
    df["year"] = df["crash_date"].dt.year
    facts = []
    all_rows = len(df)
    first_date = df["crash_date"].min().date()
    last_date = df["crash_date"].max().date()
    add(facts, "file_rows_all_plan_years", all_rows)
    add(facts, "file_date_range", f"{first_date} through {last_date}")

    for year, count in df.groupby("year", dropna=False).size().items():
        add(facts, f"all_crash_rows_year_{year}", int(count))
    years = sorted(int(y) for y in df["year"].dropna().unique())
    for year in years:
        year_start = pd.Timestamp(year=year, month=1, day=1)
        year_end = pd.Timestamp(year=year, month=12, day=31)
        dates = df.loc[df["year"] == year, "crash_date"]
        partial = dates.min() > year_start or dates.max() < year_end
        add(facts, f"year_{year}_coverage", f"{dates.min().date()} through {dates.max().date()}; {'partial' if partial else 'full calendar year'}")

    # Check every grouping/filter column before class selection.
    for col in VEHICLE_COLUMNS:
        series = df[col]
        missing_mask = series.map(is_missing_label)
        add(facts, f"{col}_missing_or_unknown_rows_all_years", int(missing_mask.sum()))
        add(facts, f"{col}_missing_or_unknown_share_all_years", f"{missing_mask.mean():.6f}")
        nonmissing = series[~missing_mask].astype(str).str.strip()
        default_mask = nonmissing.str.upper().isin({"OTHER", "UNK", "UNKNOWN VEHICLE", "NOT APPLICABLE"})
        add(facts, f"{col}_default_or_broad_other_rows_all_years", int(default_mask.sum()))
        impossible_mask = nonmissing.map(lambda label: bool(re.fullmatch(r"[\d\W_]+", label)))
        add(facts, f"{col}_impossible_format_candidate_rows_all_years", int(impossible_mask.sum()))
        if impossible_mask.any():
            candidates = sorted(nonmissing[impossible_mask].unique())
            add(facts, f"{col}_impossible_format_candidate_labels", "; ".join(candidates))
        for label, count in nonmissing.value_counts().sort_index().items():
            selected = "SUV" if is_suv(label) else ("regular passenger car" if is_car(label) else None)
            if selected:
                add(facts, f"{col}_selected_value_{label}", int(count))
        for label, count in nonmissing.value_counts().sort_index().items():
            if label.strip().upper() in {"OTHER", "UNK", "UNKNOWN VEHICLE", "NOT APPLICABLE"}:
                add(facts, f"{col}_broad_or_default_value_{label}", int(count))

    veh = df[VEHICLE_COLUMNS].apply(lambda col: col.astype("string").str.strip())
    suv_any = veh.apply(lambda col: col.map(is_suv)).any(axis=1)
    car_any = veh.apply(lambda col: col.map(is_car)).any(axis=1)
    union = suv_any | car_any
    groups = {
        "SUV_involved": suv_any,
        "regular_passenger_car_involved": car_any,
        "both_groups_overlap": suv_any & car_any,
        "either_selected_class_population": union,
    }
    for group, mask in groups.items():
        add(facts, f"rows_{group}", int(mask.sum()))
        for year, count in df.loc[mask].groupby("year").size().items():
            add(facts, f"rows_{group}_year_{year}", int(count))
    outcome_complete = df[outcome_columns].notna().all(axis=1)
    final_population = union & outcome_complete
    for col in VEHICLE_COLUMNS:
        population_series = df.loc[final_population, col]
        population_missing = population_series.map(is_missing_label)
        add(facts, f"{col}_missing_or_unknown_rows_in_final_population", int(population_missing.sum()))
        add(facts, f"{col}_missing_or_unknown_share_in_final_population", f"{population_missing.mean():.6f}")
        population_nonmissing = population_series[~population_missing].astype(str).str.strip()
        population_default = population_nonmissing.str.upper().isin({"OTHER", "UNK", "UNKNOWN VEHICLE", "NOT APPLICABLE"})
        add(facts, f"{col}_default_or_broad_other_rows_in_final_population", int(population_default.sum()))
        population_impossible = population_nonmissing.map(lambda label: bool(re.fullmatch(r"[\d\W_]+", label)))
        add(facts, f"{col}_impossible_format_candidate_rows_in_final_population", int(population_impossible.sum()))
        for label, count in population_nonmissing.value_counts().sort_index().items():
            if is_suv(label) or is_car(label):
                add(facts, f"{col}_selected_value_in_final_population_{label}", int(count))
    for group, mask in [("SUV_involved", suv_any), ("regular_passenger_car_involved", car_any), ("either_selected_class_population", union)]:
        used_rows = mask & outcome_complete
        add(facts, f"rows_{group}_with_complete_planned_outcomes", int(used_rows.sum()))
        for year, count in df.loc[used_rows].groupby("year").size().items():
            add(facts, f"rows_{group}_with_complete_planned_outcomes_year_{year}", int(count))
    for group, mask in [("SUV_involved", suv_any), ("regular_passenger_car_involved", car_any), ("either_selected_class_population", union)]:
        for outcome_col in outcome_columns:
            add(facts, f"{outcome_col}_missing_rows_{group}", int(df.loc[mask, outcome_col].isna().sum()))
        missing_any_outcome = df.loc[mask, outcome_columns].isna().any(axis=1)
        add(facts, f"rows_missing_any_planned_outcome_{group}", int(missing_any_outcome.sum()))

    pd.DataFrame(facts).drop_duplicates().to_csv(OUT / f"check_{plan_id}.csv", index=False)
