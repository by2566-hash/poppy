import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
SOURCE = (ROOT / "data" / "crashes.parquet").as_posix()
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
OUTCOME_COLS = ["number_of_persons_injured", "number_of_persons_killed"]
YEARS = list(range(2013, 2026))
UNKNOWN = {"", "UNKNOWN", "UNK", "N/A", "NA", "NULL", "NONE", "NOT REPORTED", "UNSPECIFIED", "NOT APPLICABLE", "-"}
DEFAULTS = {"0", "NONE", "UNSPECIFIED", "NOT SPECIFIED", "OTHER", "UNKNOWN"}
CATEGORIES = {
    "TAXI": {"TAXI"},
    "PASSENGER CAR/SUV/WAGON": {
        "PASSENGER VEHICLE",
        "SEDAN",
        "2 DR SEDAN",
        "4 DR SEDAN",
        "SPORT UTILITY / STATION WAGON",
        "STATION WAGON/SPORT UTILITY VEHICLE",
        "STATION WA",
        "SUV",
        "SW/SUV",
    },
}


def main():
    db = duckdb.connect()
    db.execute("SET threads=4")
    null_dates = db.execute(
        "SELECT count(*) FROM read_parquet(?) WHERE crash_date IS NULL", [SOURCE]
    ).fetchone()[0]
    cols = ", ".join(["crash_date"] + TYPE_COLS + OUTCOME_COLS)
    data = db.execute(
        f"SELECT {cols} FROM read_parquet(?) WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'",
        [SOURCE],
    ).df()
    data["year"] = pd.to_datetime(data["crash_date"]).dt.year
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    for year in YEARS:
        yr = data[data.year == year]
        dates = pd.to_datetime(yr.crash_date)
        add(f"year {year}: crash rows in requested date range", len(yr))
        add(f"year {year}: first represented crash date", dates.min().date() if len(yr) else "no rows")
        add(f"year {year}: last represented crash date", dates.max().date() if len(yr) else "no rows")
        for col in TYPE_COLS:
            vals = yr[col].astype("string").str.strip().str.upper()
            null_count = int(yr[col].isna().sum())
            blank_count = int((vals == "").fillna(False).sum())
            unknown_count = int(vals.isin(UNKNOWN - {""}).fillna(False).sum())
            missing_count = null_count + blank_count + unknown_count
            default_count = int(vals.isin(DEFAULTS).fillna(False).sum())
            share = missing_count / len(yr) if len(yr) else None
            add(f"year {year}: {col} rows missing/unknown (NULL+blank+unknown tokens)", missing_count)
            add(f"year {year}: {col} missing/unknown share", f"{share:.8f}" if share is not None else "NA")
            add(f"year {year}: {col} rows at default-like values (0/none/unspecified/other/unknown)", default_count)
            for selected in CATEGORIES["TAXI"] | CATEGORIES["PASSENGER CAR/SUV/WAGON"]:
                count = int((vals == selected).fillna(False).sum())
                add(f"year {year}: {col} exact selected label {selected} values", count)
        # Outcomes are inspected only for missingness on rows in each selected vehicle population.
        for category, labels in CATEGORIES.items():
            slot_masks = yr[TYPE_COLS].apply(
                lambda s: s.astype("string").str.strip().str.upper().isin(labels)
            )
            mask = slot_masks.any(axis=1)
            pop = yr[mask]
            add(f"year {year}: included crash rows involving {category}", len(pop))
            for col in OUTCOME_COLS:
                add(f"year {year}: {category} population rows with {col} missing", int(pop[col].isna().sum()))
            unusable = pop[OUTCOME_COLS].isna().any(axis=1)
            add(f"year {year}: {category} rows excluded because an outcome input is missing", int(unusable.sum()))
            add(f"year {year}: {category} usable crash rows after missing-outcome exclusion", int((~unusable).sum()))
    add("requested years", "2013-2025 inclusive")
    add("crash_date missing rows before year filter", null_dates)
    add("year coverage assessment", "A year is treated as partial if first represented crash date is after Jan 1 or last represented date is before Dec 31; compare observed endpoints with the calendar-year boundaries above.")
    add("missingness definition for vehicle type strings", "NULL, trimmed blank, or token in UNKNOWN set; default-like values are also counted separately. Free-text type labels have no authoritative validation list, so other impossible labels cannot be reliably identified from the supplied schema.")
    add("selected labels checked", "TAXI is case-insensitive exact TAXI in any of five vehicle_type_code columns. Passenger car/SUV/wagon is the case-insensitive exact set PASSENGER VEHICLE, SEDAN, 2 DR SEDAN, 4 DR SEDAN, SPORT UTILITY / STATION WAGON, STATION WAGON/SPORT UTILITY VEHICLE, STATION WA, SUV, and SW/SUV in any of those columns.")
    add("category overlap", "Each crash is counted once per category; a crash with both category labels appears in both groups.")
    for plan_id in (1, 2):
        pd.DataFrame(facts).to_csv(OUT / f"check_{plan_id}.csv", index=False)


if __name__ == "__main__":
    main()
