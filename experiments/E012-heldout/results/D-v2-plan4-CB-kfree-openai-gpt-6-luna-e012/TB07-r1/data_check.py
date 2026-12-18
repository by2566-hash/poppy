import csv
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = {"", "unknown", "unk", "unspecified", "not known", "not reported", "n/a", "na", "none", "null"}


def is_usable(value):
    if pd.isna(value):
        return False
    return str(value).strip().casefold() not in UNKNOWN


def is_emergency(value):
    if not is_usable(value):
        return False
    text = " ".join(str(value).casefold().replace("-", " ").replace("/", " ").split())
    return "ambulance" in text or "fire truck" in text or "firetruck" in text or "fire engine" in text


def write_check(index, facts):
    with (OUT / f"check_{index}.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows({"fact": key, "value": value} for key, value in facts)


def main():
    con = duckdb.connect()
    parquet = str(ROOT / "data" / "crashes.parquet")
    columns = ["crash_date", "number_of_persons_injured", *VEHICLE_COLUMNS]
    quoted_columns = ", ".join(f'"{column}"' for column in columns)
    df = con.execute(f"SELECT {quoted_columns} FROM read_parquet(?)", [parquet]).df()
    df["crash_date"] = pd.to_datetime(df["crash_date"], errors="coerce")
    dated = df[df["crash_date"].notna()].copy()
    dated["year"] = dated["crash_date"].dt.year
    if dated.empty:
        years = []
    else:
        years = sorted(dated["year"].unique().tolist())

    usable = pd.DataFrame({column: dated[column].map(is_usable) for column in VEHICLE_COLUMNS}, index=dated.index)
    emergency = pd.DataFrame({column: dated[column].map(is_emergency) for column in VEHICLE_COLUMNS}, index=dated.index).any(axis=1)
    any_usable = usable.any(axis=1)
    dated["vehicle_group"] = "vehicle type unavailable"
    dated.loc[any_usable, "vehicle_group"] = "other identifiable vehicle type"
    dated.loc[emergency, "vehicle_group"] = "ambulance/fire-truck involved"

    facts = []
    facts.append(("source rows with missing/unusable crash_date (excluded from all planned years)", int(df["crash_date"].isna().sum())))
    facts.append(("number of planned calendar years with usable crash_date", len(years)))
    facts.append(("planned year range", f"{years[0]}-{years[-1]}" if years else "none"))
    facts.append(("planned population rows (usable crash_date, all vehicle groups)", len(dated)))
    facts.append(("planned population rows by year", "; ".join(f"{year}: {int((dated['year'] == year).sum())}" for year in years)))

    partial = []
    for year in years:
        one_year = dated[dated["year"] == year]
        first = one_year["crash_date"].min().date().isoformat()
        last = one_year["crash_date"].max().date().isoformat()
        full_start, full_end = f"{year}-01-01", f"{year}-12-31"
        if first != full_start or last != full_end:
            partial.append(f"{year}: {first} through {last}")
    facts.append(("years covered only in part (observed first/last crash_date)", "; ".join(partial) if partial else "none; all planned years span Jan 1-Dec 31"))

    facts.append(("group rows by year (ambulance/fire-truck involved)", "; ".join(f"{year}: {int(((dated['year'] == year) & (dated['vehicle_group'] == 'ambulance/fire-truck involved')).sum())}" for year in years)))
    facts.append(("group rows by year (other identifiable vehicle type)", "; ".join(f"{year}: {int(((dated['year'] == year) & (dated['vehicle_group'] == 'other identifiable vehicle type')).sum())}" for year in years)))
    facts.append(("group rows by year (vehicle type unavailable)", "; ".join(f"{year}: {int(((dated['year'] == year) & (dated['vehicle_group'] == 'vehicle type unavailable')).sum())}" for year in years)))

    for column in VEHICLE_COLUMNS:
        values = dated[column]
        missing = values.isna() | values.astype("string").str.strip().str.casefold().isin(UNKNOWN)
        facts.append((f"{column}: missing/unknown/default token rows in planned years", int(missing.sum())))
        facts.append((f"{column}: blank/unknown/unspecified placeholder rows in planned years", int(missing.sum())))
        facts.append((f"{column}: missing/unknown/default token rows by year", "; ".join(f"{year}: {int(missing[dated['year'] == year].sum())}" for year in years)))
        facts.append((f"{column}: impossible-value check", "not applicable: nominal vehicle-type text has no numeric validity range; no exhaustive allowed-code list supplied"))

    for column in ["vehicle_type_code1", *VEHICLE_COLUMNS]:
        if column == "vehicle_type_code1":
            facts.append(("vehicle type unavailable (all five vehicle type fields missing/unknown) rows", int((~any_usable).sum())))
            facts.append(("vehicle type unavailable rows by year", "; ".join(f"{year}: {int(((dated['year'] == year) & (~any_usable)).sum())}" for year in years)))
            break

    outcome_missing = dated["number_of_persons_injured"].isna()
    facts.append(("number_of_persons_injured missing rows in planned population (no outcome values counted)", int(outcome_missing.sum())))
    facts.append(("number_of_persons_injured missing rows by year (no outcome values counted)", "; ".join(f"{year}: {int(outcome_missing[dated['year'] == year].sum())}" for year in years)))
    facts.append(("number_of_persons_injured missing rows by vehicle group (no outcome values counted)", "; ".join(f"{group}: {int(outcome_missing[dated['vehicle_group'] == group].sum())}" for group in ["ambulance/fire-truck involved", "other identifiable vehicle type", "vehicle type unavailable"])))
    facts.append(("analysis denominator rows (nonmissing number_of_persons_injured) by group and year; no outcome values counted", "; ".join(f"{year} {group}: {int(((dated['year'] == year) & (dated['vehicle_group'] == group) & (~outcome_missing)).sum())}" for year in years for group in ["ambulance/fire-truck involved", "other identifiable vehicle type", "vehicle type unavailable"])))

    # Both framings use the same population, grouping, filters, and outcome column.
    write_check(1, facts)
    write_check(2, facts)


if __name__ == "__main__":
    main()
