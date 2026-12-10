import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = {"", "unknown", "unspecified", "not applicable", "n/a", "na", "not known", "80", "1"}


def add(rows, fact, value):
    rows.append({"fact": fact, "value": value})


con = duckdb.connect()
df = con.execute(
    "SELECT crash_date, " + ", ".join(f'"{c}"' for c in FACTORS)
    + f" FROM read_parquet('{DATA.as_posix()}')"
).df()
df["crash_date"] = pd.to_datetime(df["crash_date"])
df["year"] = df["crash_date"].dt.year
all_years = sorted(df["year"].dropna().unique().astype(int).tolist())

for plan_id in (1, 2):
    rows = []
    add(rows, "total_rows_in_plan_years", len(df))
    add(rows, "years_in_file_and_plan", ", ".join(map(str, all_years)))
    first = df["crash_date"].min()
    last = df["crash_date"].max()
    add(rows, "file_date_min_max", f"{first.date()} to {last.date()}")
    for year in all_years:
        ydf = df[df["year"] == year]
        add(rows, f"rows_in_plan_population_year_{year}", len(ydf))
        lo = ydf["crash_date"].min().date()
        hi = ydf["crash_date"].max().date()
        add(rows, f"year_coverage_{year}", f"{lo} to {hi}; calendar year {year}")

    normalized = pd.DataFrame({c: df[c].astype("string").str.strip().str.casefold() for c in FACTORS})
    informative = ~normalized.isna() & ~normalized.isin(UNKNOWN)
    has_named_factor = informative.any(axis=1)
    for year in all_years:
        mask = df["year"] == year
        add(rows, f"rows_with_at_least_one_named_factor_year_{year}", int((mask & has_named_factor).sum()))

    for col in FACTORS:
        raw = df[col]
        clean = raw.astype("string").str.strip()
        norm = clean.str.casefold()
        missing = raw.isna() | norm.isin(UNKNOWN)
        add(rows, f"{col}_missing_or_unknown_rows_all_years", int(missing.sum()))
        add(rows, f"{col}_missing_or_unknown_share_all_years", f"{missing.mean():.6f}")
        for year in all_years:
            mask = df["year"] == year
            n = int(mask.sum())
            miss_n = int((missing & mask).sum())
            add(rows, f"{col}_missing_or_unknown_rows_{year}", miss_n)
            add(rows, f"{col}_missing_or_unknown_share_{year}", f"{miss_n / n:.6f}" if n else "NA")
            for token in sorted(UNKNOWN):
                token_n = int(((norm == token) & mask).sum())
                if token_n:
                    add(rows, f"{col}_invalid_value_{json.dumps(token)}_rows_{year}", token_n)
            alcohol_n = int(((norm == "alcohol involvement") & mask).sum())
            add(rows, f"{col}_alcohol_involvement_rows_{year}", alcohol_n)
            # Preserve all factor labels and their annual counts to detect label drift.
            counts = clean[mask & ~missing].value_counts(dropna=True)
            for label, count in counts.items():
                label_key = json.dumps(str(label), ensure_ascii=False)
                add(rows, f"{col}_recorded_value_count_year_{year}_{label_key}", int(count))

    OUT.joinpath(f"check_{plan_id}.csv").write_text(pd.DataFrame(rows).to_csv(index=False))
