import json
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
SELECTED = {
    "driver inattention/distraction",
    "cell phone (hand-held)",
    "cell phone (hands-free)",
    "texting",
    "other electronic device",
    "listening/using headphones",
    "outside car distraction",
    "passenger distraction",
    "eating or drinking",
    "using on board navigation device",
}
UNKNOWN = {"", "unknown", "unspecified", "not stated", "not reported", "n/a", "na", "null", "none"}

con = duckdb.connect()
data_path = str(ROOT / "data" / "crashes.parquet").replace("'", "''")
columns = ["crash_date", *FACTORS]
df = con.execute(
    "SELECT " + ", ".join(columns) + f" FROM read_parquet('{data_path}')"
).df()
df["crash_date"] = pd.to_datetime(df["crash_date"], errors="coerce")
df["year"] = df["crash_date"].dt.year
years = sorted(int(y) for y in df["year"].dropna().unique())

for option_id in (1, 2):
    plan = json.loads((OUT / f"plan_{option_id}.json").read_text())
    # The initial plan covers all represented years; rows without a usable crash_date
    # cannot be assigned to its calendar-year grouping.
    pop = df[df["year"].notna()].copy()
    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})

    add("years_in_file", ", ".join(map(str, years)))
    add("rows_without_usable_crash_date_excluded_from_year_grouping", int(df["year"].isna().sum()))
    add("population_rows_all_years", len(pop))
    for year in years:
        add(f"population_rows_year_{year}", int((pop["year"] == year).sum()))
        yr = pop[pop["year"] == year]["crash_date"]
        first, last = yr.min().date(), yr.max().date()
        partial = first != pd.Timestamp(year, 1, 1).date() or last != pd.Timestamp(year, 12, 31).date()
        add(f"year_{year}_date_coverage", f"{first} through {last}; partial={str(partial).lower()}")

    for col in FACTORS:
        vals = pop[col].astype("string")
        norm = vals.str.strip().str.casefold()
        missing = vals.isna() | norm.isin(UNKNOWN)
        add(f"{col}_missing_or_unknown_all_years", int(missing.sum()))
        add(f"{col}_missing_or_unknown_share_all_years", f"{missing.mean():.6f}")
        default = norm.value_counts(dropna=True)
        default_value = default.index[0] if len(default) and default.iloc[0] > 0 else "none"
        default_count = int(default.iloc[0]) if len(default) else 0
        add(f"{col}_most_common_value_all_years", f"{default_value}: {default_count}")
        nonmissing_values = sorted(set(norm[~missing].dropna().tolist()))
        add(f"{col}_distinct_nonmissing_values", " | ".join(nonmissing_values))
        numeric_labels = norm[~missing].str.fullmatch(r"\d+")
        add(f"{col}_numeric_only_nonmissing_labels_all_years", int(numeric_labels.sum()))
        add(f"{col}_numeric_only_label_values_all_years", " | ".join(sorted(set(norm[~missing][numeric_labels].dropna().tolist()))))
        typo = norm == "illnes"
        add(f"{col}_illnes_typo_all_years", int(typo.sum()))
        for year in years:
            idx = pop["year"] == year
            yr_norm = norm[idx]
            yr_missing = missing[idx]
            add(f"{col}_year_{year}_missing_or_unknown", f"{int(yr_missing.sum())}/{int(idx.sum())} ({yr_missing.mean():.6f})")
            yr_numeric = numeric_labels[idx]
            if yr_numeric.any():
                add(f"{col}_year_{year}_numeric_only_nonmissing_labels", int(yr_numeric.sum()))
            if (typo[idx]).any():
                add(f"{col}_year_{year}_illnes_typo", int(typo[idx].sum()))
            for selected in sorted(SELECTED):
                count = int((yr_norm == selected).sum())
                if count:
                    add(f"{col}_year_{year}_selected_{selected}", count)
            # Explicitly report a common default/missing sentinel when it is present.
            for sentinel in ("unspecified", "unknown", "not stated", "not reported"):
                count = int((yr_norm == sentinel).sum())
                if count:
                    add(f"{col}_year_{year}_default_{sentinel}", count)

    pd.DataFrame(facts).to_csv(OUT / f"check_{option_id}.csv", index=False)
