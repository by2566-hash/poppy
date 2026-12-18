import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
TARGET = "Driver Inattention/Distraction"
UNKNOWN = {
    "", "unknown", "unk", "unspecified", "not specified", "not reported",
    "not known", "n/a", "na", "none", "null", "missing", "not applicable", "illnes",
}


def missing_like(value):
    if pd.isna(value):
        return True
    text = str(value).strip()
    return text.casefold() in UNKNOWN or text.isdigit()


def save_facts(facts, path):
    pd.DataFrame(facts, columns=["fact", "value"]).to_csv(path, index=False)


def main():
    cols = ", ".join(["crash_date"] + FACTORS)
    frame = duckdb.query(
        f"SELECT {cols} FROM read_parquet('{ROOT / 'data' / 'crashes.parquet'}')"
    ).df()
    frame["year"] = pd.to_datetime(frame["crash_date"]).dt.year
    frame["usable_count"] = frame[FACTORS].apply(
        lambda row: sum(not missing_like(v) for v in row), axis=1
    )
    frame["any_usable_factor"] = frame["usable_count"].gt(0)

    date_facts = []
    for year, group in frame.groupby("year", sort=True):
        first = pd.to_datetime(group["crash_date"]).min().date()
        last = pd.to_datetime(group["crash_date"]).max().date()
        expected_first = pd.Timestamp(year=int(year), month=1, day=1).date()
        expected_last = pd.Timestamp(year=int(year), month=12, day=31).date()
        complete = first == expected_first and last == expected_last
        date_facts.extend([
            (f"year {year}: crash rows", len(group)),
            (f"year {year}: observed date range", f"{first} to {last}"),
            (f"year {year}: edge-year coverage", "complete by observed date bounds" if complete else "partial by observed date bounds"),
            (f"year {year}: rows with at least one usable factor entry", int(group["any_usable_factor"].sum())),
        ])
    date_facts.append(("all years: crash rows", len(frame)))
    save_facts(date_facts, OUT / "check_1.csv")

    for plan_id in (1, 2, 3):
        facts = []
        yearly_sizes = []
        for year, group in frame.groupby("year", sort=True):
            first = pd.to_datetime(group["crash_date"]).min().date()
            last = pd.to_datetime(group["crash_date"]).max().date()
            complete = (
                first == pd.Timestamp(year=int(year), month=1, day=1).date()
                and last == pd.Timestamp(year=int(year), month=12, day=31).date()
            )
            facts.extend([
                (f"year {year}: observed date range", f"{first} to {last}"),
                (f"year {year}: edge-year coverage", "complete by observed date bounds" if complete else "partial by observed date bounds"),
            ])
            facts.extend([
                (f"year {year}: total crash rows in yearly population", len(group)),
                (f"year {year}: rows with at least one usable factor entry", int(group["any_usable_factor"].sum())),
            ])
            yearly_sizes.append((int(year), len(group), int(group["any_usable_factor"].sum())))
            for col in FACTORS:
                miss = group[col].map(missing_like)
                facts.append((f"year {year}: {col} missing-like rows", int(miss.sum())))
                facts.append((f"year {year}: {col} missing-like share", f"{miss.mean():.8f}"))
                facts.append((f"year {year}: {col} NULL rows", int(group[col].isna().sum())))
                facts.append((f"year {year}: {col} Unspecified default rows", int(group[col].map(lambda x: not pd.isna(x) and str(x).strip().casefold() == "unspecified").sum())))
                facts.append((f"year {year}: {col} numeric/unrecognized rows", int(group[col].map(lambda x: not pd.isna(x) and str(x).strip().isdigit()).sum())))
                facts.append((f"year {year}: {col} malformed Illnes typo rows", int(group[col].map(lambda x: not pd.isna(x) and str(x).strip().casefold() == "illnes").sum())))
                target_count = int(group[col].map(lambda x: False if pd.isna(x) else str(x).strip() == TARGET).sum())
                facts.append((f"year {year}: {col} exact target-value rows ({TARGET})", target_count))
        facts.append(("all years: total crash rows", len(frame)))
        for col in FACTORS:
            miss = frame[col].map(missing_like)
            facts.append((f"all years: {col} missing-like rows", int(miss.sum())))
            facts.append((f"all years: {col} missing-like share", f"{miss.mean():.8f}"))
            facts.append((f"all years: {col} NULL rows", int(frame[col].isna().sum())))
            facts.append((f"all years: {col} Unspecified default rows", int(frame[col].map(lambda x: not pd.isna(x) and str(x).strip().casefold() == "unspecified").sum())))
            facts.append((f"all years: {col} numeric/unrecognized rows", int(frame[col].map(lambda x: not pd.isna(x) and str(x).strip().isdigit()).sum())))
            facts.append((f"all years: {col} malformed Illnes typo rows", int(frame[col].map(lambda x: not pd.isna(x) and str(x).strip().casefold() == "illnes").sum())))
            # Check for placeholder/default pile-ups without counting any outcome.
            values = frame[col].dropna().map(lambda x: str(x).strip())
            counts = values.value_counts()
            for value, count in counts.items():
                if value.casefold() in UNKNOWN or value == TARGET:
                    facts.append((f"all years: {col} value count ({value or '<empty>'})", int(count)))
        for i in range(1, len(yearly_sizes)):
            prev_year, prev_all, prev_usable = yearly_sizes[i - 1]
            year, this_all, this_usable = yearly_sizes[i]
            facts.append((f"yearly population change {prev_year} to {year}: all crash rows", this_all - prev_all))
            facts.append((f"yearly population change {prev_year} to {year}: rows with usable factor entry", this_usable - prev_usable))
        save_facts(facts, OUT / f"check_{plan_id}.csv")

    # A value inventory is limited to the five plan factor columns and is used
    # to identify malformed or placeholder codes in the data-check review.
    inventory = []
    for col in FACTORS:
        values = frame[col].map(lambda x: "<NULL>" if pd.isna(x) else str(x).strip())
        for value, count in values.value_counts(dropna=False).items():
            inventory.append((f"{col}: observed value {value}", int(count)))
    save_facts(inventory, OUT / "factor_value_inventory.csv")


if __name__ == "__main__":
    main()
