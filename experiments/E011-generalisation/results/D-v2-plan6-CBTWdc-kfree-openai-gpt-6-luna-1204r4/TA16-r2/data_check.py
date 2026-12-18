import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = {"", "unknown", "unspecified", "not reported", "not known", "n/a", "na", "none", "null", "missing"}


def missing_mask(series):
    normalized = series.fillna("").astype(str).str.strip().str.casefold()
    # Numeric-only entries are not factor labels in these descriptive string fields,
    # so count them with missing/unknown/impossible values as directed by the plan.
    impossible_numeric = normalized.str.fullmatch(r"\d+")
    return series.isna() | normalized.isin(UNKNOWN) | impossible_numeric


def run(option_id):
    # Only dates and the factor fields used to classify/groups crashes are read.
    frame = duckdb.connect().execute(
        f"SELECT crash_date, {', '.join(FACTORS)} FROM read_parquet(?)",
        [str(PARQUET)],
    ).df()
    frame["crash_date"] = pd.to_datetime(frame["crash_date"])
    frame["year"] = frame["crash_date"].dt.year
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": value})

    add("population rows across all years", str(len(frame)))
    add("row counts by year", json.dumps({str(int(y)): int(n) for y, n in frame.groupby("year").size().items()}, sort_keys=True))
    min_date, max_date = frame["crash_date"].min(), frame["crash_date"].max()
    add("file date range", f"{min_date.date()} through {max_date.date()}")
    year_counts = frame.groupby("year").size()
    for year in sorted(frame["year"].dropna().unique()):
        subset = frame.loc[frame["year"] == year]
        first, last = subset["crash_date"].min(), subset["crash_date"].max()
        partial = first.month != 1 or first.day != 1 or last.month != 12 or last.day != 31
        add(f"year {int(year)} coverage", f"{first.date()} through {last.date()}; {'partial' if partial else 'full'} calendar year; {len(subset)} rows")

    for column in FACTORS:
        mask = missing_mask(frame[column])
        add(f"{column}: missing/unknown/impossible rows overall", f"{int(mask.sum())} / {len(frame)} ({mask.mean():.6%})")
        for year in sorted(frame["year"].dropna().unique()):
            subset = frame.loc[frame["year"] == year, column]
            miss = missing_mask(subset)
            add(f"{column}: year {int(year)} missing/unknown/impossible", f"{int(miss.sum())} / {len(subset)} ({miss.mean():.6%})")
            normalized = subset.fillna("<NULL>").astype(str).str.strip()
            counts = normalized.value_counts(dropna=False).sort_index()
            add(f"{column}: year {int(year)} value counts", json.dumps({str(k): int(v) for k, v in counts.items()}, ensure_ascii=False, sort_keys=True))

    alcohol = frame[FACTORS].apply(lambda col: col.fillna("").astype(str).str.strip().str.casefold().eq("alcohol involvement"))
    frame["alcohol_recorded"] = alcohol.any(axis=1)
    frame["alcohol_class"] = frame["alcohol_recorded"].map({True: "Alcohol Involvement recorded", False: "No Alcohol Involvement recorded"})
    for year, subset in frame.groupby("year", sort=True):
        class_counts = subset["alcohol_class"].value_counts().to_dict()
        add(f"year {int(year)} derived alcohol-group row counts", json.dumps({k: int(v) for k, v in class_counts.items()}, sort_keys=True))
        for column in FACTORS:
            values = subset[column].fillna("").astype(str).str.strip().str.casefold()
            n_alcohol = int(values.eq("alcohol involvement").sum())
            add(f"{column}: year {int(year)} Alcohol Involvement value count", str(n_alcohol))

    pd.DataFrame(facts).to_csv(OUT / f"check_{option_id}.csv", index=False)


if __name__ == "__main__":
    for option in (1, 2):
        run(option)
