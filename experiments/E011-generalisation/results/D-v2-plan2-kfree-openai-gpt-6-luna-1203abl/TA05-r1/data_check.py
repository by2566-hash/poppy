import csv
import datetime
import json
import re
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
SUV_PATTERN = re.compile(r"\bSUV\b|SPORT\s+UTILITY", re.I)
CAR_PATTERN = re.compile(r"\b(PASSENGER\s+VEHICLE|SEDAN|COUPE|HATCHBACK|CAR|2\s*DR|4\s*DR)\b", re.I)
MISSING_TOKEN = re.compile(
    r"^(UNKNOWN|UNSPECIFIED|NOT\s+REPORTED|NOT\s+KNOWN|N/?A|NA|NONE|NULL|UNK|OTHER)$",
    re.I,
)


def is_suv(value):
    return bool(value and SUV_PATTERN.search(value.strip()))


def is_car(value):
    return bool(value and CAR_PATTERN.search(value.strip()))


def make_check(plan_id, outcome_columns):
    plan = json.loads((OUT / f"plan_{plan_id}.json").read_text())
    columns = ["crash_date", *outcome_columns, *TYPE_COLUMNS]
    sql_columns = ", ".join(f'"{name}"' for name in columns)
    con = duckdb.connect()
    df = con.execute(
        f"SELECT {sql_columns} FROM read_parquet(?)",
        [str(PARQUET)],
    ).fetchdf()
    df["crash_date"] = __import__("pandas").to_datetime(df["crash_date"])
    type_values = df[TYPE_COLUMNS].fillna("").astype(str)
    has_suv = type_values.apply(lambda col: col.map(is_suv)).any(axis=1)
    has_car = type_values.apply(lambda col: col.map(is_car)).any(axis=1)
    selected = df.loc[has_suv | has_car].copy()
    selected["year"] = selected["crash_date"].dt.year
    suv_rows = df.loc[has_suv]
    car_rows = df.loc[has_car]

    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    add("population rows (union of SUV- or regular-car-involved crashes)", len(selected))
    add("SUV-involved crash rows", len(suv_rows))
    add("regular-car-involved crash rows", len(car_rows))
    if len(df):
        file_min = df["crash_date"].min().date()
        file_max = df["crash_date"].max().date()
        add("file date range", f"{file_min} through {file_max}")
        add("years represented in file", ", ".join(map(str, sorted(df["crash_date"].dt.year.dropna().unique()))))
        for year, year_rows in selected.groupby("year", sort=True):
            add(f"population rows in {year}", len(year_rows))
            add(f"SUV-involved crash rows in {year}", int(has_suv.loc[year_rows.index].sum()))
            add(f"regular-car-involved crash rows in {year}", int(has_car.loc[year_rows.index].sum()))
        first_year, last_year = int(df["crash_date"].dt.year.min()), int(df["crash_date"].dt.year.max())
        for year in sorted(df["crash_date"].dt.year.dropna().unique()):
            year = int(year)
            partial = (year == first_year and file_min > datetime.date(year, 1, 1)) or (
                year == last_year and file_max < datetime.date(year, 12, 31)
            )
            if partial:
                start = file_min if year == first_year else datetime.date(year, 1, 1)
                end = file_max if year == last_year else datetime.date(year, 12, 31)
                add(f"{year} file coverage", f"partial calendar year; file dates {start} through {end}")
            else:
                add(f"{year} file coverage", "full calendar-year span within file date range")

    for col in TYPE_COLUMNS:
        raw = df.loc[selected.index, col]
        normalized = raw.fillna("").astype(str).str.strip()
        blank = raw.notna() & normalized.eq("")
        default = normalized.map(lambda x: bool(MISSING_TOKEN.fullmatch(x)))
        null_or_default = raw.isna() | blank | default
        default_count = normalized.map(lambda x: bool(MISSING_TOKEN.fullmatch(x))).sum()
        add(f"{col} missing-like/default rows in population", int(null_or_default.sum()))
        add(f"{col} explicit default-token rows in population", int(default_count))
        add(f"{col} NULL rows in population", int(raw.isna().sum()))
        add(f"{col} blank-string rows in population", int(blank.sum()))
        classifiable = normalized.map(lambda x: is_suv(x) or is_car(x))
        add(f"{col} unclassified nonmissing labels in population", int((~null_or_default & ~classifiable).sum()))

    for col in outcome_columns:
        add(f"{col} missing rows in population", int(selected[col].isna().sum()))
        add(f"{col} missing rows in SUV group", int(suv_rows[col].isna().sum()))
        add(f"{col} missing rows in regular-car group", int(car_rows[col].isna().sum()))
    outcome_missing = selected[outcome_columns].isna().any(axis=1)
    add("rows missing any required outcome column", int(outcome_missing.sum()))
    add("rows missing any required outcome column in SUV group", int((has_suv & df[outcome_columns].isna().any(axis=1)).sum()))
    add("rows missing any required outcome column in regular-car group", int((has_car & df[outcome_columns].isna().any(axis=1)).sum()))

    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(facts)


if __name__ == "__main__":
    make_check(1, ["number_of_persons_injured"])
    make_check(2, ["number_of_persons_injured", "number_of_persons_killed"])
