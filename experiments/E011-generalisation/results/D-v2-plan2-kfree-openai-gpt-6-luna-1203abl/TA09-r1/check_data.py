import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent
vehicle_columns = [f"vehicle_type_code{i}" for i in range(1, 6)]

con = duckdb.connect()
columns = ", ".join(["crash_date"] + vehicle_columns)
df = con.execute(f"SELECT {columns} FROM read_parquet(?)", [str(DATA)]).df()
df["year"] = df["crash_date"].dt.year
years = sorted(int(y) for y in df["year"].dropna().unique())
unknown_tokens = {"", "UNKNOWN", "UNK", "UNSPECIFIED", "N/A", "NA", "NULL", "NONE"}
default_tokens = {"OTHER", "OTHER VEHICLE", "UNSPECIFIED", "UNKNOWN", "UNK", "N/A", "NA", "NONE"}

facts = []


def add(fact, value):
    facts.append((fact, str(value)))


add("overall population rows across represented years", len(df))
add("represented calendar years", ",".join(map(str, years)))
add("overall date coverage min", df["crash_date"].min().date())
add("overall date coverage max", df["crash_date"].max().date())

for year in years:
    part = df[df["year"] == year]
    dates = part["crash_date"]
    add(f"{year} population rows", len(part))
    add(f"{year} date coverage min", dates.min().date())
    add(f"{year} date coverage max", dates.max().date())
    for col in vehicle_columns:
        normalized = part[col].astype("string").str.strip().str.upper()
        missing = part[col].isna() | normalized.isin(unknown_tokens)
        add(f"{year} {col} missing/unknown rows", int(missing.sum()))
        for token in sorted(default_tokens):
            count = int((normalized == token).sum())
            if count:
                add(f"{year} {col} default/placeholder {token} rows", count)

for col in vehicle_columns:
    normalized = df[col].astype("string").str.strip().str.upper()
    missing = df[col].isna() | normalized.isin(unknown_tokens)
    add(f"overall {col} missing/unknown rows", int(missing.sum()))
    for token in sorted(default_tokens):
        count = int((normalized == token).sum())
        if count:
            add(f"overall {col} default/placeholder {token} rows", count)

complete_years = df[df["year"].between(2013, 2025)]
add("2013-2025 population rows", len(complete_years))
add("2013-2025 date coverage min", complete_years["crash_date"].min().date())
add("2013-2025 date coverage max", complete_years["crash_date"].max().date())
for col in vehicle_columns:
    normalized = complete_years[col].astype("string").str.strip().str.upper()
    missing = complete_years[col].isna() | normalized.isin(unknown_tokens)
    add(f"2013-2025 {col} missing/unknown rows", int(missing.sum()))
    for token in sorted(default_tokens):
        count = int((normalized == token).sum())
        if count:
            add(f"2013-2025 {col} default/placeholder {token} rows", count)

with (OUT / "check_1.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)
with (OUT / "check_2.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)
