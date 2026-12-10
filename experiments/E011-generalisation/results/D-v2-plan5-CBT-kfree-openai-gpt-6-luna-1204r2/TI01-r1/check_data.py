import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
YEARS = range(2013, 2026)
CODE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
OUTCOME_COLUMNS = ["number_of_persons_injured", "number_of_persons_killed"]
MISSING_MARKERS = {
    "", "unknown", "unk", "not known", "not stated", "not reported",
    "not provided", "unspecified", "undetermined", "unable to determine",
    "n/a", "na", "none", "null", "-", "0",
}


def missingish(value):
    if pd.isna(value):
        return True
    return str(value).strip().casefold() in MISSING_MARKERS


def matches(value, kind):
    if missingish(value):
        return False
    text = str(value).strip().upper()
    if kind == "taxi":
        return "TAXI" in text
    if "TAXI" in text:
        return False
    return any(token in text for token in ("SEDAN", "PASSENGER VEHICLE", "SPORT UTILITY VEHICLE"))


def main():
    OUT.mkdir(exist_ok=True)
    cols = ["crash_date", *CODE_COLUMNS, *OUTCOME_COLUMNS]
    select = ", ".join(f'"{c}"' for c in cols)
    df = duckdb.sql(
        f"SELECT {select} FROM read_parquet(?) "
        "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'",
        params=[str(PARQUET)],
    ).df()
    df["year"] = pd.to_datetime(df["crash_date"]).dt.year
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": value})

    add("all eligible-year crash rows", len(df))
    for year in YEARS:
        year_df = df[df.year == year]
        date_min = pd.to_datetime(year_df.crash_date).min()
        date_max = pd.to_datetime(year_df.crash_date).max()
        add(f"year {year}: rows in date range", len(year_df))
        add(f"year {year}: observed date coverage", "no rows" if not len(year_df) else f"{date_min.date()} through {date_max.date()}")

        for column in CODE_COLUMNS:
            miss = year_df[column].map(missingish)
            add(f"year {year}: {column} missing/default rows (pre-filter)", int(miss.sum()))
            add(f"year {year}: {column} missing/default share (pre-filter)", f"{miss.mean():.8f}" if len(year_df) else "NA")
            series = year_df.loc[~miss, column].astype(str).str.strip()
            upper = series.str.upper()
            add(f"year {year}: {column} values containing TAXI rows", int(upper.str.contains("TAXI", regex=False).sum()))
            add(f"year {year}: {column} values containing SEDAN rows", int(upper.str.contains("SEDAN", regex=False).sum()))
            add(f"year {year}: {column} values containing PASSENGER VEHICLE rows", int(upper.str.contains("PASSENGER VEHICLE", regex=False).sum()))
            add(f"year {year}: {column} values containing SPORT UTILITY VEHICLE rows", int(upper.str.contains("SPORT UTILITY VEHICLE", regex=False).sum()))
            for value, count in series.value_counts().items():
                if matches(value, "taxi") or matches(value, "car"):
                    add(f"year {year}: {column} value {value!r} rows", int(count))

        for kind, label in (("taxi", "taxi"), ("car", "private-car proxy")):
            mask = year_df[CODE_COLUMNS].apply(lambda col: col.map(lambda value: matches(value, kind))).any(axis=1)
            population = year_df.loc[mask]
            add(f"year {year}: {label} eligible crash rows (denominator)", int(mask.sum()))
            for outcome in OUTCOME_COLUMNS:
                add(f"year {year}: {label} population rows missing {outcome}", int(population[outcome].isna().sum()))
            add(
                f"year {year}: {label} population rows missing either summed outcome",
                int(population[OUTCOME_COLUMNS].isna().any(axis=1).sum()),
            )

    pd.DataFrame(facts).to_csv(OUT / "check_1.csv", index=False)
    pd.DataFrame(facts).to_csv(OUT / "check_2.csv", index=False)
    print(json.dumps({"rows": len(df), "years": {
        str(year): {
            "rows": int((df.year == year).sum()),
            "taxi_rows": int(df.loc[df.year == year, CODE_COLUMNS].apply(lambda col: col.map(lambda v: matches(v, "taxi"))).any(axis=1).sum()),
            "private_car_proxy_rows": int(df.loc[df.year == year, CODE_COLUMNS].apply(lambda col: col.map(lambda v: matches(v, "car"))).any(axis=1).sum()),
        } for year in YEARS
    }}, indent=2))


if __name__ == "__main__":
    main()
