import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
VEHICLE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = {"", "unknown", "unspecified", "not reported", "n/a", "na", "null", "none", "missing"}


def missing_like(value):
    if pd.isna(value):
        return True
    text = str(value).strip().casefold()
    return text in UNKNOWN or text.startswith("unk") or text.isdigit()


con = duckdb.connect()
cols = ", ".join(["crash_date", "number_of_persons_killed", *VEHICLE_COLS])
df = con.execute(f"SELECT {cols} FROM read_parquet(?)", [str(PARQUET)]).fetchdf()
df["year"] = pd.to_datetime(df["crash_date"], errors="coerce").dt.year
facts = []


def add(fact, value):
    facts.append({"fact": fact, "value": str(value)})


add("rows_total_in_plan_population", len(df))
add("rows_missing_crash_date", int(df["crash_date"].isna().sum()))
valid_years = sorted(int(y) for y in df["year"].dropna().unique())
add("calendar_years_with_valid_crash_date", ", ".join(map(str, valid_years)))
year_rows = df.groupby("year", dropna=True).size()
for year, n in year_rows.items():
    add(f"rows_in_plan_population_year_{int(year)}", int(n))

def add_largest_adjacent_change(series, label):
    entries = [(int(y), int(v)) for y, v in series.items()]
    changes = [(abs(bv - av), ay, av, by, bv) for (ay, av), (by, bv) in zip(entries, entries[1:]) if by == ay + 1]
    if changes:
        delta, ay, av, by, bv = max(changes)
        signed = bv - av
        add(f"largest_adjacent_year_change_{label}", f"{ay}={av} to {by}={bv}; change={signed:+d} rows; absolute_change={delta}")

add_largest_adjacent_change(year_rows, "all_crash_rows")
complete_year_rows = year_rows.loc[(year_rows.index >= 2013) & (year_rows.index <= 2025)]
add_largest_adjacent_change(complete_year_rows, "all_crash_rows_2013_2025")

dates = pd.to_datetime(df["crash_date"], errors="coerce")
for year in valid_years:
    observed = dates[dates.dt.year == year]
    first, last = observed.min(), observed.max()
    full = first == pd.Timestamp(year=year, month=1, day=1) and last == pd.Timestamp(year=year, month=12, day=31)
    add(f"year_coverage_{year}", f"min={first.date()}, max={last.date()}, spans_calendar_boundaries={full}")

killed = pd.to_numeric(df["number_of_persons_killed"], errors="coerce")
add("number_of_persons_killed_missing_or_non_numeric_rows", int(killed.isna().sum()))
add("number_of_persons_killed_negative_impossible_rows", int((killed < 0).sum()))
add("number_of_persons_killed_zero_default_rows", int((killed == 0).sum()))
add("number_of_persons_killed_positive_rows_selected_by_fatal_filter", int((killed > 0).sum()))
fatal_rows_by_year = df.loc[killed > 0].groupby("year").size()
for year, n in fatal_rows_by_year.items():
    add(f"crash_rows_selected_by_fatal_filter_year_{int(year)}", int(n))
add_largest_adjacent_change(fatal_rows_by_year, "fatal_crash_rows")
fatal_complete_year_rows = fatal_rows_by_year.loc[(fatal_rows_by_year.index >= 2013) & (fatal_rows_by_year.index <= 2025)]
add_largest_adjacent_change(fatal_complete_year_rows, "fatal_crash_rows_2013_2025")
for year in valid_years:
    mask = df["year"] == year
    ky = killed[mask]
    n = int(mask.sum())
    add(f"number_of_persons_killed_year_{year}_missing_share", f"{int(ky.isna().sum())}/{n} ({ky.isna().mean():.6f})")
    for val, count in ky.value_counts(dropna=False).sort_index(na_position="first").items():
        label = "NULL/non-numeric" if pd.isna(val) else str(val)
        add(f"number_of_persons_killed_year_{year}_value_{label}", int(count))

for col in VEHICLE_COLS:
    miss = df[col].map(missing_like)
    add(f"{col}_missing_like_rows_population", int(miss.sum()))
    add(f"{col}_missing_like_share_population", f"{int(miss.sum())}/{len(df)} ({miss.mean():.6f})")
    for year in valid_years:
        mask = df["year"] == year
        vals = df.loc[mask, col]
        vm = vals.map(missing_like)
        add(f"{col}_year_{year}_missing_like_share", f"{int(vm.sum())}/{int(mask.sum())} ({vm.mean():.6f})")
        for value, count in vals.fillna("<NULL>").astype(str).value_counts().sort_index().items():
            add(f"{col}_year_{year}_value_{value}", int(count))

vehicle_missing = df[VEHICLE_COLS].apply(lambda s: s.map(missing_like))
no_known_vehicle_label = vehicle_missing.all(axis=1)
truck_label = df[VEHICLE_COLS].apply(
    lambda s: s.fillna("").astype(str).str.contains(r"truck", case=False, regex=True)
).any(axis=1)
add("all_five_vehicle_type_columns_missing_like_rows", int(no_known_vehicle_label.sum()))
add("truck_labeled_rows_using_literal_word_truck", int(truck_label.sum()))
add("known_vehicle_label_rows_without_literal_word_truck", int((~no_known_vehicle_label & ~truck_label).sum()))
for year in valid_years:
    mask = df["year"] == year
    n = int(mask.sum())
    add(f"vehicle_status_year_{year}_truck_labeled_rows", int((mask & truck_label).sum()))
    add(f"vehicle_status_year_{year}_no_known_label_rows", int((mask & no_known_vehicle_label).sum()))
    add(f"vehicle_status_year_{year}_known_but_not_truck_labeled_rows", int((mask & ~no_known_vehicle_label & ~truck_label).sum()))
    add(f"vehicle_status_year_{year}_truck_label_share", f"{int((mask & truck_label).sum())}/{n} ({(mask & truck_label).sum()/n:.6f})")

for index, path in [(1, OUT / "check_1.csv"), (2, OUT / "check_2.csv")]:
    pd.DataFrame(facts).to_csv(path, index=False)

for index in (1, 2):
    plan_path = OUT / f"plan_{index}.json"
    plan = json.loads(plan_path.read_text())
    plan["data_check_meaning_and_decisions"] = "Pending interpretation of the saved check file."
    plan_path.write_text(json.dumps(plan, indent=2) + "\n")
