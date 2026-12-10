import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
YEARS = [2022, 2023, 2024, 2025]


def run(plan_id):
    plan = json.loads((OUT / f"plan_{plan_id}.json").read_text())
    cols = "crash_date, borough" + (", latitude" if plan_id == 2 else "")
    con = duckdb.connect()
    parquet_path = str(DATA).replace("'", "''")
    con.execute(f"CREATE VIEW crashes AS SELECT {cols} FROM read_parquet('{parquet_path}')")
    facts = []

    def add(fact, value):
        facts.append((fact, str(value)))

    year_list = ",".join(map(str, YEARS))
    source = con.execute(
        f"""SELECT * FROM crashes
            WHERE crash_date >= DATE '{YEARS[0]}-01-01'
              AND crash_date < DATE '{YEARS[-1] + 1}-01-01'"""
    ).df()
    add("dated source rows in planned years (candidate universe before borough filter)", len(source))

    for year in YEARS:
        src = source[source.crash_date.dt.year == year]
        pop = src[src.borough.fillna("").str.strip().str.lower() == "manhattan"]
        add(f"{year} candidate source rows", len(src))
        add(f"{year} Manhattan population rows", len(pop))
        if len(src):
            dates = src.crash_date
            months = sorted(dates.dt.month.unique().tolist())
            first, last = dates.min().date(), dates.max().date()
            partial = first > dates.iloc[0].replace(month=1, day=1).date() or last < dates.iloc[0].replace(month=12, day=31).date()
            add(
                f"{year} source date coverage",
                f"{first} through {last}; {len(months)} distinct calendar months; "
                f"{'partial year' if partial else 'spans full calendar-year endpoints'}; months present={months}",
            )
        else:
            add(f"{year} source date coverage", "no dated source rows")

        borough = src.borough
        missing_borough = borough.isna() | borough.astype("string").str.strip().eq("").fillna(False) | borough.astype("string").str.strip().str.lower().isin(
            ["unknown", "unspecified", "n/a", "na", "null", "none", "0"]
        )
        add(f"{year} borough missing/unknown/default in candidate universe", int(missing_borough.sum()))
        normalized_borough = borough.astype("string").str.strip().str.lower()
        unexpected_borough = normalized_borough.notna() & ~normalized_borough.isin(
            ["manhattan", "bronx", "brooklyn", "queens", "staten island", "unknown", "unspecified", "n/a", "na", "null", "none", "0", ""]
        )
        add(f"{year} unexpected nonempty borough labels in candidate universe", int(unexpected_borough.sum()))
        add(f"{year} borough case/whitespace-normalized Manhattan rows", int((borough.fillna("").str.strip().str.lower() == "manhattan").sum()))
        if plan_id == 2:
            lat = pop.latitude
            missing = lat.isna()
            impossible = lat.notna() & ((lat < -90) | (lat > 90))
            default = lat.notna() & (lat == 0)
            add(f"{year} Manhattan rows with missing latitude", int(missing.sum()))
            add(f"{year} Manhattan rows with impossible latitude outside [-90, 90]", int(impossible.sum()))
            add(f"{year} Manhattan rows piled at latitude default 0", int(default.sum()))
            valid = lat.notna() & ~impossible & ~default
            add(f"{year} Manhattan rows with usable non-default latitude", int(valid.sum()))

    borough_all = source.borough
    missing_borough_all = borough_all.isna() | borough_all.astype("string").str.strip().eq("").fillna(False) | borough_all.astype("string").str.strip().str.lower().isin(
        ["unknown", "unspecified", "n/a", "na", "null", "none", "0"]
    )
    add("all planned years borough missing/unknown/default in candidate universe", int(missing_borough_all.sum()))
    normalized_borough_all = borough_all.astype("string").str.strip().str.lower()
    unexpected_borough_all = normalized_borough_all.notna() & ~normalized_borough_all.isin(
        ["manhattan", "bronx", "brooklyn", "queens", "staten island", "unknown", "unspecified", "n/a", "na", "null", "none", "0", ""]
    )
    add("all planned years unexpected nonempty borough labels in candidate universe", int(unexpected_borough_all.sum()))
    add("all planned years case/whitespace-normalized Manhattan population rows", int((borough_all.fillna("").str.strip().str.lower() == "manhattan").sum()))

    if plan_id == 2:
        manhattan = source[source.borough.fillna("").str.strip().str.lower() == "manhattan"]
        lat = manhattan.latitude
        missing = lat.isna()
        impossible = lat.notna() & ((lat < -90) | (lat > 90))
        default = lat.notna() & (lat == 0)
        add("all Manhattan rows with missing latitude", int(missing.sum()))
        add("all Manhattan rows with impossible latitude outside [-90, 90]", int(impossible.sum()))
        add("all Manhattan rows piled at latitude default 0", int(default.sum()))
        add("all Manhattan rows with usable non-default latitude", int((lat.notna() & ~impossible & ~default).sum()))

    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
    con.close()


for i in (1, 2):
    run(i)
