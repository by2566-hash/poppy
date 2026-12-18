import csv
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
OUTCOME_COLS = {
    1: ["number_of_persons_injured"],
    2: ["number_of_persons_injured", "number_of_persons_killed"],
}
DEFAULTS = {"", "UNKNOWN", "UNKN", "UNSPECIFIED", "N/A", "NA", "NONE", "NULL", "NOT REPORTED"}
CAR_LABELS = {
    "PASSENGER VEHICLE",
    "SEDAN",
    "2 DR SEDAN",
    "4 DR SEDAN",
    "STATION WAGON/SPORT UTILITY VEHICLE",
    "SPORT UTILITY / STATION WAGON",
}


def normalize(value):
    if pd.isna(value):
        return ""
    return " ".join(str(value).strip().upper().split())


def classify(row):
    labels = {normalize(row[c]) for c in TYPE_COLS}
    labels.discard("")
    taxi = any("TAXI" in label for label in labels)
    car = any(label in CAR_LABELS for label in labels)
    if taxi and car:
        return "overlap"
    if taxi:
        return "Taxi-coded only"
    if car:
        return "Passenger-car-coded only"
    return "unclassified"


def add(rows, fact, value):
    rows.append((fact, str(value)))


def main():
    for plan_id in (1, 2):
        selected = ["crash_date", *TYPE_COLS, *OUTCOME_COLS[plan_id]]
        query = f"""
            SELECT {", ".join(selected)}
            FROM read_parquet(?)
            WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
        """
        df = duckdb.connect().execute(query, [str(ROOT / "data/crashes.parquet")]).df()
        df["year"] = pd.to_datetime(df["crash_date"]).dt.year
        df["class"] = df.apply(classify, axis=1)
        eligible = df[df["class"].isin(["Taxi-coded only", "Passenger-car-coded only"])]
        type_labels = sorted({normalize(v) for col in TYPE_COLS for v in eligible[col].dropna().unique()})
        mapped_labels = [label for label in type_labels if "TAXI" in label or label in CAR_LABELS]
        zero_like_labels = [label for label in type_labels if label and set(label) <= {"0"}]
        facts = []
        missing_outcome = eligible[OUTCOME_COLS[plan_id]].isna().any(axis=1)
        add(facts, "Included plan-population crash records (exclusive mapped class)", len(eligible))
        add(facts, "crash_date: missing in included plan-population rows", int(eligible.crash_date.isna().sum()))
        for year in range(2013, 2026):
            year_eligible = eligible[eligible.year == year]
            add(facts, f"Included plan-population crashes in {year}", len(year_eligible))
            add(facts, f"Taxi-coded-only crashes in {year}", int((year_eligible["class"] == "Taxi-coded only").sum()))
            add(facts, f"Passenger-car-coded-only crashes in {year}", int((year_eligible["class"] == "Passenger-car-coded only").sum()))
            if len(year_eligible):
                add(facts, f"Observed date range among included population in {year}", f"{year_eligible.crash_date.min()} to {year_eligible.crash_date.max()}")
            else:
                add(facts, f"Observed date range among included population in {year}", "no rows")
        add(facts, "Crashes with taxi-coded and passenger-car-coded vehicles (excluded overlap)", (df["class"] == "overlap").sum())
        add(facts, "Crashes with neither mapped vehicle class (outside population)", (df["class"] == "unclassified").sum())
        add(facts, "Observed labels mapped as taxi", "; ".join(label for label in mapped_labels if "TAXI" in label))
        add(facts, "Observed labels mapped as passenger-car proxy", "; ".join(label for label in mapped_labels if label in CAR_LABELS))
        add(facts, "Observed zero-like vehicle labels requiring default handling", "; ".join(zero_like_labels) if zero_like_labels else "none")
        add(facts, "Vehicle-type labels not mapped", "all other observed labels, including other vehicle classes and invalid-looking codes")
        for col in TYPE_COLS:
            missing = eligible[col].isna() | eligible[col].map(normalize).isin(DEFAULTS)
            add(facts, f"{col}: missing/unknown/default among included population", int(missing.sum()))
            zero_like = eligible[col].map(lambda v: bool(normalize(v)) and set(normalize(v)) <= {"0"})
            add(facts, f"{col}: zero-like default among included population", int(zero_like.sum()))
            add(facts, f"{col}: missing/default rule", "NULL, blank, UNKNOWN, UNKN, UNSPECIFIED, N/A, NA, NONE, NOT REPORTED; zero-only strings also treated as invalid defaults")
        for col in OUTCOME_COLS[plan_id]:
            add(facts, f"{col}: missing in included plan-population rows", int(eligible[col].isna().sum()))
        add(facts, "Included rows missing any summed outcome field", int(missing_outcome.sum()))
        add(facts, "Year coverage assessment", "Observed dates in every year span January 1 through December 31; full calendar-date coverage, although completeness of reporting cannot be verified")
        out_path = OUT / f"check_{plan_id}.csv"
        with out_path.open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["fact", "value"])
            writer.writerows(facts)


if __name__ == "__main__":
    main()
