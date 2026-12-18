import csv
import re
from collections import Counter

import duckdb
import pandas as pd


ROOT = "."
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
OUTCOME_COLS = [
    "number_of_persons_injured",
    "number_of_persons_killed",
]
UNKNOWN = {"unknown", "unspecified", "not reported", "not known", "n/a", "na", "null", "none", "not applicable"}
DEFAULTS = {"unknown", "unspecified", "not reported", "other", "not applicable"}


def normalized(v):
    return "" if pd.isna(v) else str(v).strip().casefold()


def is_missing(v):
    n = normalized(v)
    return not n or n in UNKNOWN


def is_taxi(v):
    return "taxi" in normalized(v)


def is_private_car(v):
    n = normalized(v)
    return bool(re.search(r"sedan|passenger vehicle|station wagon|sport utility|\bsuv\b|convertible|coupe|hatchback", n))


con = duckdb.connect()
columns = ", ".join(["crash_date", *TYPE_COLS, *OUTCOME_COLS])
df = con.execute(
    f"SELECT {columns} FROM read_parquet('{ROOT}/data/crashes.parquet') "
    "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
).fetchdf()
df["year"] = df["crash_date"].dt.year
facts = []
outcome_facts_1 = []
outcome_facts_2 = []


def fact(name, value):
    facts.append((name, str(value)))


fact("scope.years", "2013-2025 inclusive")
fact("scope.rows_in_years", len(df))
for year in range(2013, 2026):
    yd = df[df.year == year]
    fact(f"rows.year.{year}", len(yd))
    if len(yd):
        fact(f"date_coverage.year.{year}", f"{yd.crash_date.min().date()} through {yd.crash_date.max().date()}")
    else:
        fact(f"date_coverage.year.{year}", "no rows")

type_norm = pd.DataFrame({col: df[col].map(normalized) for col in TYPE_COLS})
type_missing = type_norm.apply(lambda s: s.eq("") | s.isin(UNKNOWN))
all_type_values = set()
for col in TYPE_COLS:
    vals = type_norm[col]
    missing_n = int(type_missing[col].sum())
    default_counts = Counter(v for v in vals if v in DEFAULTS)
    fact(f"column.{col}.missing_rows", missing_n)
    fact(f"column.{col}.missing_share", f"{missing_n / len(df):.8f}" if len(df) else "NA")
    fact(f"column.{col}.default_value_counts", "; ".join(f"{k}={v}" for k, v in sorted(default_counts.items())) or "none")
    fact(f"column.{col}.impossible_value_assessment", "not countable from supplied schema: VARCHAR vehicle-type labels are open-coded and no valid-label dictionary is supplied")
    all_type_values.update(vals[~type_missing[col]])
    for year in range(2013, 2026):
        year_mask = df.year.eq(year)
        m = int(type_missing.loc[year_mask, col].sum())
        n = int(year_mask.sum())
        fact(f"column.{col}.year.{year}.missing_rows_share", f"{m}/{n} ({m / n:.8f})" if n else "0/0 (NA)")

taxi_labels = sorted(v for v in all_type_values if is_taxi(v))
private_labels = sorted(v for v in all_type_values if is_private_car(v))
fact("group_definition.taxi_observed_labels", " | ".join(taxi_labels) or "none")
fact("group_definition.private_car_observed_labels", " | ".join(private_labels) or "none")
fact("group_definition.unrecognized_nonmissing_unique_labels", len(all_type_values - set(taxi_labels) - set(private_labels)))
for year in range(2013, 2026):
    year_mask = df.year.eq(year)
    for col in TYPE_COLS:
        for label in (taxi_labels + private_labels):
            label_rows = int(type_norm.loc[year_mask, col].eq(label).sum())
            if label_rows:
                fact(f"selected_value_rows.year.{year}.{col}.{label}", label_rows)

group_masks = {
    "taxi-labeled": type_norm.apply(lambda s: s.str.contains("taxi", regex=False)).any(axis=1),
    "private-passenger-car-labeled": type_norm.apply(
        lambda s: s.str.contains(r"sedan|passenger vehicle|station wagon|sport utility|\bsuv\b|convertible|coupe|hatchback", regex=True)
    ).any(axis=1),
}
for group, group_mask in group_masks.items():
    fact(f"population.{group}.rows_2013_2025", int(group_mask.sum()))
    for year in range(2013, 2026):
        year_mask = df.year.eq(year)
        inds_mask = group_mask & year_mask
        n_group_year = int(inds_mask.sum())
        fact(f"population.{group}.rows.year.{year}", n_group_year)
        for col in TYPE_COLS:
            vals = type_norm.loc[inds_mask, col]
            miss = int(type_missing.loc[inds_mask, col].sum())
            defaults = Counter(v for v in vals if v in DEFAULTS)
            fact(f"population.{group}.{col}.year.{year}.missing_rows_share", f"{miss}/{n_group_year} ({miss / n_group_year:.8f})" if n_group_year else "0/0 (NA)")
            fact(f"population.{group}.{col}.year.{year}.default_value_counts", "; ".join(f"{k}={v}" for k, v in sorted(defaults.items())) or "none")
        labels = taxi_labels if group == "taxi-labeled" else private_labels
        for label in labels:
            label_rows = int(type_norm.loc[inds_mask].eq(label).any(axis=1).sum())
            if label_rows:
                fact(f"selected_label_rows.{group}.year.{year}.{label}", label_rows)
        for col in OUTCOME_COLS:
            missing_n = int(df.loc[inds_mask, col].isna().sum())
            outcome_fact = (f"outcome_column.{col}.missing_rows.{group}.year.{year}", str(missing_n))
            outcome_facts_1.append(outcome_fact)
            if col == "number_of_persons_killed":
                outcome_facts_2.append(outcome_fact)

for group, group_mask in group_masks.items():
    for col in OUTCOME_COLS:
        missing_n = int(df.loc[group_mask, col].isna().sum())
        outcome_facts_1.append((f"outcome_column.{col}.missing_rows.{group}.total", str(missing_n)))
        if col == "number_of_persons_killed":
            outcome_facts_2.append((f"outcome_column.{col}.missing_rows.{group}.total", str(missing_n)))

with open("out/check_1.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts + outcome_facts_1)
with open("out/check_2.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts + outcome_facts_2)

print(f"Checked {len(df)} crash rows in 2013-2025; wrote {len(facts) + len(outcome_facts_1)} plan 1 facts and {len(facts) + len(outcome_facts_2)} plan 2 facts.")
print(f"Taxi labels: {taxi_labels}")
print(f"Private-car labels: {private_labels}")
