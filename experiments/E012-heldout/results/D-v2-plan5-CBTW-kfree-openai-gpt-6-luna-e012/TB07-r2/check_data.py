import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = {"UNKNOWN", "UNK", "UNKN", "N/A", "NA", "NONE", "NOT REPORTED", "UNSPECIFIED", "NULL", "0", "-", "?", "NIL"}
PLACEHOLDER_CHECK = {"UNKNOWN", "UNK", "UNKN", "N/A", "NA", "NONE", "NOT REPORTED", "UNSPECIFIED", "NULL", "0", "-", "?", "NIL", "OTHER"}


def main():
    con = duckdb.connect()
    cols = ", ".join(["crash_date", "number_of_persons_injured", *TYPE_COLUMNS])
    df = con.execute(f"SELECT {cols} FROM read_parquet(?)", [str(DATA)]).fetchdf()
    df["crash_date"] = __import__("pandas").to_datetime(df["crash_date"], errors="coerce")
    invalid_date_rows = int(df.crash_date.isna().sum())
    df = df[df.crash_date.notna()].copy()
    df["year"] = df.crash_date.dt.year
    df["emergency_match"] = False
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    add("Rows with missing/invalid crash_date excluded before year assignment", invalid_date_rows)
    add("Rows with valid crash_date in planned dated population", len(df))
    add("Vehicle type domain check", "No authoritative allowed-value codebook is supplied; explicit placeholder sentinels are counted, but arbitrary impossible free-text codes cannot be enumerated from the schema alone.")
    for year, part in df.groupby("year", sort=True):
        add(f"Rows with valid crash_date in {year}", len(part))
        lo, hi = part.crash_date.min().date(), part.crash_date.max().date()
        add(f"Date coverage in {year}", f"{lo} through {hi}")
        partial = lo > lo.replace(month=1, day=1) or hi < hi.replace(month=12, day=31)
        add(f"{year} is partial in file", partial)

    for col in TYPE_COLUMNS:
        vals = df[col].astype("string").str.strip()
        upper = vals.str.upper()
        missing = vals.isna() | vals.eq("").fillna(False) | upper.isin(UNKNOWN).fillna(False)
        # No finite allowed-value dictionary is supplied for these free-text codes;
        # blanks and explicit unknown/not-reported sentinels are the identifiable missing forms.
        add(f"{col} rows missing/unknown overall", int(missing.sum()))
        add(f"{col} rows with blank string overall", int((vals.eq("").fillna(False)).sum()))
        add(f"{col} rows with explicit unknown sentinel overall", int(upper.isin(UNKNOWN).fillna(False).sum()))
        for token in sorted(PLACEHOLDER_CHECK):
            add(f"{col} placeholder/default candidate {token!r} rows overall", int((upper == token).fillna(False).sum()))
        for year, part in df.groupby("year", sort=True):
            pv = part[col].astype("string").str.strip()
            pu = pv.str.upper()
            pmissing = pv.isna() | pv.eq("").fillna(False) | pu.isin(UNKNOWN).fillna(False)
            add(f"{col} {year} missing/unknown share", f"{int(pmissing.sum())}/{len(part)} = {pmissing.mean():.6f}")
            for token in sorted(PLACEHOLDER_CHECK):
                add(f"{col} {year} placeholder/default candidate {token!r} row count", int((pu == token).fillna(False).sum()))
            selected = pu.str.contains(r"AMBULANCE|FIRE\s*TRUCK", regex=True, na=False)
            for value, count in part.loc[selected, col].astype("string").value_counts(dropna=False).sort_index().items():
                add(f"{col} {year} selected value {value!r} row count", int(count))
            df.loc[part.index[selected], "emergency_match"] = True

    for year, part in df.groupby("year", sort=True):
        add(f"{year} crashes with recorded ambulance/fire-truck type", int(part.emergency_match.sum()))
        add(f"{year} crashes without matching recorded ambulance/fire-truck type", int((~part.emergency_match).sum()))

    # Injury outcome check: only missingness is inspected, not values or outcome totals.
    outcome_missing = df.number_of_persons_injured.isna()
    add("number_of_persons_injured missing rows in dated population", int(outcome_missing.sum()))
    add("Eligible rows with nonmissing number_of_persons_injured", int((~outcome_missing).sum()))
    for year, part in df.groupby("year", sort=True):
        missing_n = int(part.number_of_persons_injured.isna().sum())
        add(f"number_of_persons_injured missing rows in {year}", missing_n)
        add(f"Eligible rows with nonmissing number_of_persons_injured in {year}", len(part) - missing_n)
        eligible = part[part.number_of_persons_injured.notna()]
        add(f"Eligible ambulance/fire-truck group rows in {year}", int(eligible.emergency_match.sum()))
        add(f"Eligible no-match group rows in {year}", int((~eligible.emergency_match).sum()))

    for option_id in (1, 2):
        with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["fact", "value"])
            writer.writeheader()
            writer.writerows(facts)


if __name__ == "__main__":
    main()
