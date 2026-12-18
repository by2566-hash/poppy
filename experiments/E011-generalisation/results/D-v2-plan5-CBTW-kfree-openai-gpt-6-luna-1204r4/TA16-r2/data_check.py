import csv
import json
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
con = duckdb.connect()
cols = ", ".join(["crash_date"] + FACTORS)
rows = con.execute(f"SELECT {cols} FROM read_parquet(?)", [str(ROOT / "data/crashes.parquet")]).fetchdf()
rows["year"] = rows["crash_date"].dt.year
dated = rows[rows["year"].notna()].copy()
years = sorted(int(y) for y in dated["year"].unique())
first_date = rows["crash_date"].min()
last_date = rows["crash_date"].max()
sentinels = {"", "unknown", "unk", "unspecified", "not reported", "not known", "n/a", "na", "none", "null", "not applicable", "not provided"}

def missing_like(value):
    if value is None or (isinstance(value, float) and value != value):
        return True
    text = str(value).strip().casefold()
    return text in sentinels

def alcohol(value):
    return isinstance(value, str) and value.strip().casefold() == "alcohol involvement"

facts = []
def add(fact, value):
    facts.append({"fact": fact, "value": str(value)})

add("All crash rows in file", len(rows))
add("Rows with missing crash_date; not assignable to a year", int(rows["crash_date"].isna().sum()))
add("Date coverage", f"{first_date.date()} through {last_date.date()}")
add("Year coverage", f"{years[0]}-{years[-1]}")
for year in years:
    year_rows = dated[dated["year"] == year]
    add(f"Rows with crash_date in {year}", len(year_rows))
    dates = year_rows["crash_date"]
    add(f"Observed date span in {year}", f"{dates.min().date()} through {dates.max().date()}")
    expected_start = f"{year}-01-01"
    expected_end = f"{year}-12-31"
    add(f"Year {year} partial-year check", "yes" if str(dates.min().date()) != expected_start or str(dates.max().date()) != expected_end else "no (date endpoints span the calendar year)")

for col in FACTORS:
    values = dated[col]
    miss = values.map(missing_like)
    add(f"{col}: missing/unknown/default-like over dated rows", f"{int(miss.sum())} / {len(values)} ({miss.mean():.6%})")
    observed = values[~miss].astype(str).str.strip()
    common = observed.value_counts().head(10)
    add(f"{col}: most common non-missing values overall (possible pileups)", json.dumps({k: int(v) for k, v in common.items()}, ensure_ascii=False))
    add(f"{col}: Alcohol Involvement exact case-insensitive count overall", int(values.map(alcohol).sum()))
    for year in years:
        yr = dated[dated["year"] == year][col]
        yrmiss = yr.map(missing_like)
        add(f"{col}: missing/unknown/default-like share in {year}", f"{int(yrmiss.sum())} / {len(yr)} ({yrmiss.mean():.6%})")
        add(f"{col}: Alcohol Involvement exact case-insensitive rows in {year}", int(yr.map(alcohol).sum()))

for idx in (1, 2):
    with (OUT / f"check_{idx}.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(facts)
    plan_path = OUT / f"plan_{idx}.json"
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    plan["data_check"] = {
        "source": f"check_{idx}.csv",
        "findings_summary": "See check CSV for annual row counts, date coverage and factor-column missing/unknown/default-like shares and selected alcohol-factor counts by year.",
        "impact_and_decisions": None,
        "changes_to_plan": None,
    }
    plan_path.write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
