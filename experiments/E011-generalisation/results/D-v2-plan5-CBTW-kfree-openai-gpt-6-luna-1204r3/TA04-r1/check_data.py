import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
FIRST_YEAR = 2012
LAST_YEAR = 2026
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = {"", "UNSPECIFIED", "UNKNOWN", "NOT REPORTED", "NOT KNOWN", "N/A", "NA", "NULL", "NONE"}
TARGET = "Driver Inattention/Distraction"
KNOWN_CATEGORIES = {
    "Accelerator Defective", "Aggressive Driving/Road Rage", "Alcohol Involvement", "Animals Action",
    "Backing Unsafely", "Brakes Defective", "Cell Phone (hand-Held)", "Cell Phone (hand-held)", "Cell Phone (hands-free)",
    "Driver Inattention/Distraction", "Driver Inexperience", "Driverless/Runaway Vehicle", "Drugs (Illegal)",
    "Failure to Keep Right", "Fatigued/Drowsy", "Fell Asleep", "Following Too Closely", "Glare",
    "Headlights Defective", "Illness", "Illnes", "Lane Marking Improper/Inadequate", "Listening to Audio",
    "Listening/Using Headphones", "Eating or Drinking", "Texting", "Tinted Windows", "Using On Board Navigation Device",
    "Vehicle Vandalism", "Failure to Yield Right-of-Way", "Passing Too Closely", "Shoulders Defective/Improper",
    "Windshield Inadequate", "Drugs (illegal)",
    "Lost Consciousness", "Obstruction/Debris", "Other Electronic Device", "Other Lighting Defects",
    "Other Vehicular", "Outside Car Distraction", "Oversized Vehicle", "Passenger Distraction",
    "Passing or Lane Usage Improper", "Pavement Defective", "Pavement Slippery",
    "Pedestrian/Bicyclist/Other Pedestrian Error/Confusion", "Physical Disability", "Prescription Medication",
    "Reaction to Other Uninvolved Vehicle", "Reaction to Uninvolved Vehicle", "Steering Failure", "Tire Failure/Inadequate", "Tow Hitch Defective",
    "Traffic Control Device Improper/Non-Working", "Traffic Control Disregarded", "Turning Improperly",
    "Unsafe Lane Changing", "Unsafe Speed", "View Obstructed/Limited",
}
KNOWN_NORMALIZED = {value.casefold() for value in KNOWN_CATEGORIES}


def missing(value):
    if value is None or pd.isna(value):
        return True
    return str(value).strip().upper() in UNKNOWN


def put(rows, fact, value):
    rows.append({"fact": fact, "value": value})


def main():
    con = duckdb.connect()
    cols = ", ".join(["crash_date", *FACTORS])
    df = con.execute(
        f"SELECT {cols} FROM read_parquet(?) WHERE crash_date >= DATE '{FIRST_YEAR}-01-01' "
        f"AND crash_date < DATE '{LAST_YEAR + 1}-01-01'",
        [str(DATA)],
    ).df()
    df["crash_date"] = pd.to_datetime(df["crash_date"])
    df["year"] = df["crash_date"].dt.year

    for option_id in (1, 2, 3):
        plan = json.loads((OUT / f"plan_{option_id}.json").read_text())
        rows = []
        put(rows, "planned years", f"{FIRST_YEAR}-{LAST_YEAR}")
        for year in range(FIRST_YEAR, LAST_YEAR + 1):
            part = df[df.year == year]
            put(rows, f"rows in planned year {year}", len(part))
            if len(part):
                put(rows, f"date coverage in {year}", f"{part.crash_date.min().date()} through {part.crash_date.max().date()}")
                first_day = pd.Timestamp(year=year, month=1, day=1)
                last_day = pd.Timestamp(year=year, month=12, day=31)
                put(rows, f"calendar-year completeness {year}", "complete" if part.crash_date.min() <= first_day and part.crash_date.max() >= last_day else "partial")
            else:
                put(rows, f"date coverage in {year}", "no rows")
                put(rows, f"calendar-year completeness {year}", "absent")

            for col in FACTORS:
                miss = part[col].map(missing)
                put(rows, f"{col} missing/unknown in {year} (rows)", int(miss.sum()))
                put(rows, f"{col} missing/unknown in {year} (share)", f"{miss.mean():.6f}" if len(part) else "NA")
                unspecified = part[col].map(lambda x: x is not None and not pd.isna(x) and str(x).strip().casefold() == "unspecified")
                put(rows, f"{col} Unspecified default value in {year} (rows)", int(unspecified.sum()))
                selected = part[col].map(lambda x: False if missing(x) else str(x).strip().casefold() == TARGET.casefold())
                put(rows, f"{col} value={TARGET!r} in {year} (rows)", int(selected.sum()))
                unexpected = part[col].map(lambda x: False if missing(x) else str(x).strip().casefold() not in KNOWN_NORMALIZED)
                put(rows, f"{col} unexpected/impossible category in {year} (rows)", int(unexpected.sum()))
                if unexpected.any():
                    values = sorted({str(x).strip() for x in part.loc[unexpected, col].dropna()})
                    put(rows, f"{col} unexpected/impossible values in {year}", " | ".join(values))

        if option_id == 3:
            usable = df[FACTORS].apply(
                lambda c: c.map(lambda x: not missing(x) and str(x).strip().casefold() in KNOWN_NORMALIZED)
            )
            all_unusable = ~usable.any(axis=1)
            for year in range(FIRST_YEAR, LAST_YEAR + 1):
                part_idx = df.year == year
                put(rows, f"rows excluded by option 3 all-factor-unusable filter in {year}", int((all_unusable & part_idx).sum()))
                put(rows, f"option 3 denominator rows with at least one usable factor in {year}", int((~all_unusable & part_idx).sum()))

        pd.DataFrame(rows, columns=["fact", "value"]).to_csv(OUT / f"check_{option_id}.csv", index=False)
        print(f"wrote check_{option_id}.csv with {len(rows)} facts; rows checked={len(df)}; plan={plan['final_plan']['metric']}")


if __name__ == "__main__":
    main()
