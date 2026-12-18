import json
import re

import duckdb
import pandas as pd


DATA = "./data/crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
MATCH = re.compile(r"distraction|cell\s*phone|texting", re.IGNORECASE)
MISSING = {"", "unknown", "unspecified", "not reported", "not stated", "not known", "not applicable", "n/a", "na", "null", "missing"}
DEFAULT = {"unspecified"}

for option_id, columns in ((1, FACTORS), (2, FACTORS), (3, FACTORS[:1])):
    df = duckdb.query(
        "SELECT crash_date, " + ", ".join(columns) + f" FROM read_parquet('{DATA}')"
    ).to_df()
    df["crash_date"] = pd.to_datetime(df["crash_date"])
    df["year"] = df["crash_date"].dt.year
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    add("source crash rows", len(df))
    add("crash_date | rows missing", int(df["crash_date"].isna().sum()))
    add("crash_date | impossible values", "none identifiable; the stored column is DATE typed and all non-null values parse as dates")
    years = sorted(int(y) for y in df["year"].dropna().unique())
    for year in years:
        part = df[df["year"] == year]
        first = part["crash_date"].min().date()
        last = part["crash_date"].max().date()
        days = (pd.Timestamp(year=year + 1, month=1, day=1) - pd.Timestamp(year=year, month=1, day=1)).days
        full = first == pd.Timestamp(year=year, month=1, day=1).date() and last == pd.Timestamp(year=year, month=12, day=31).date()
        add(f"population rows | year={year}", len(part))
        add(f"date coverage | year={year}", f"{first} through {last}; {'full calendar year' if full else 'partial calendar year'} ({days} calendar days in year)")

    for column in columns:
        raw = df[column]
        normalized = raw.astype("string").str.strip().str.casefold()
        missing = raw.isna() | normalized.isin(MISSING)
        default = normalized.isin(DEFAULT)
        add(f"{column} | all plan-year rows missing-like", int(missing.sum()))
        add(f"{column} | all plan-year rows default Unspecified", int(default.sum()))
        add(f"{column} | impossible values", "not countable from the provided schema; factor values are open text categories with no supplied valid-value list")
        for year in years:
            indexes = df["year"] == year
            n = int(indexes.sum())
            miss_n = int((missing & indexes).sum())
            add(f"{column} | year={year} rows missing-like", miss_n)
            add(f"{column} | year={year} missing-like share", f"{miss_n / n:.8f}" if n else "NA")
            add(f"{column} | year={year} rows default Unspecified", int((default & indexes).sum()))
            values = raw[indexes].dropna().astype(str).str.strip()
            selected = values[values.str.contains(MATCH, na=False)]
            if selected.empty:
                add(f"{column} | year={year} selected values", "none")
            else:
                for value, count in selected.value_counts().sort_index().items():
                    add(f"{column} | year={year} selected value={value}", int(count))

    pd.DataFrame(facts, columns=["fact", "value"]).to_csv(f"./out/check_{option_id}.csv", index=False)
