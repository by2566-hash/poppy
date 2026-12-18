import csv
import re
from collections import Counter

import duckdb


DATA = "./data/crashes.parquet"
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
OUTCOME_COLS = ["number_of_persons_injured", "number_of_persons_killed"]
SUV_RE = re.compile(r"SUV|SPORT\s*UTILITY|^SUBN$", re.I)
CAR_RE = re.compile(r"SEDAN|COUPE|HATCHBACK|^(?:2\s*DR|4\s*DR)$", re.I)
MISSING_RE = re.compile(r"^(?:|UNKNOWN.*|UNK.*|UKN.*|N/?A|N\?A|NONE|NULL|NOT REPORTED|NOT KNOWN|NOT PROVIDED|NOT AVAILABLE|UNSPECIFIED|UNDEFINED|NIL|N/?D|NIU|U/?K|X|0+|[-?]+)$", re.I)


def normalize(v):
    return "" if v is None else str(v).strip().upper()


def is_suv(v):
    return bool(SUV_RE.search(normalize(v)))


def is_car(v):
    return bool(CAR_RE.search(normalize(v)))


rows = duckdb.query(
    "SELECT crash_date, " + ", ".join(TYPE_COLS + OUTCOME_COLS)
    + f" FROM read_parquet('{DATA}')"
).fetchall()
facts = []


def add(fact, value):
    facts.append((fact, value))


years = Counter()
total_rows = len(rows)
missing_date_rows = sum(row[0] is None for row in rows)
eligible_by_year = Counter()
type_code_counts = Counter()
missing_type = Counter()
unknown_type = Counter()
missing_outcome = Counter()
missing_outcome_by_year = {col: Counter() for col in OUTCOME_COLS}
groups = Counter()
final_rows_by_year = {col: Counter() for col in OUTCOME_COLS}
final_groups = {col: Counter() for col in OUTCOME_COLS}
pop_rows = 0
pop_both = 0
all_target_rows = 0
dates = []

for row in rows:
    crash_date = row[0]
    if crash_date is None:
        continue
    year = crash_date.year
    years[year] += 1
    dates.append(crash_date)
    codes = row[1:6]
    for col, value in zip(TYPE_COLS, codes):
        norm = normalize(value)
        type_code_counts[(col, norm or "<MISSING>")] += 1
        if not norm or MISSING_RE.fullmatch(norm):
            missing_type[col] += 1
        if not norm or MISSING_RE.fullmatch(norm):
            unknown_type[col] += 1
    suv = any(is_suv(v) for v in codes)
    car = any(is_car(v) for v in codes)
    if suv or car:
        all_target_rows += 1
        eligible_by_year[year] += 1
        pop_rows += 1
        pop_both += int(suv and car)
        groups["SUV-involved"] += int(suv)
        groups["regular-car-involved"] += int(car)
        groups["both"] += int(suv and car)
        groups["SUV only"] += int(suv and not car)
        groups["regular car only"] += int(car and not suv)
        for col, value in zip(OUTCOME_COLS, row[6:8]):
            if value is None:
                missing_outcome[col] += 1
                missing_outcome_by_year[col][year] += 1
            else:
                final_rows_by_year[col][year] += 1
                if suv:
                    final_groups[col]["SUV-involved"] += 1
                if car:
                    final_groups[col]["regular-car-involved"] += 1

add("file row count", total_rows)
add("rows with missing crash_date", missing_date_rows)
add("file row count with nonmissing crash_date", sum(years.values()))
add("first crash_date", min(dates).isoformat() if dates else "none")
add("last crash_date", max(dates).isoformat() if dates else "none")
add("calendar coverage", "; ".join(
    f"{y}: {'partial' if (min(d for d in dates if d.year == y).month, min(d for d in dates if d.year == y).day) != (1, 1) or (max(d for d in dates if d.year == y).month, max(d for d in dates if d.year == y).day) != (12, 31) else 'full-year dates observed'}"
    for y in sorted(years)
))
add("eligible distinct crash rows (SUV or regular car reported)", pop_rows)
add("eligible rows reporting both target types", pop_both)
add("crash group row counts before outcome missingness exclusion", "; ".join(f"{g}: {groups[g]}" for g in ("SUV-involved", "regular-car-involved", "both", "SUV only", "regular car only")))
add("eligible rows by year", "; ".join(f"{y}: {eligible_by_year[y]}" for y in sorted(years)))
add("all dated crash rows by year", "; ".join(f"{y}: {years[y]}" for y in sorted(years)))
for col in OUTCOME_COLS:
    add(f"final population rows with {col} available", sum(final_rows_by_year[col].values()))
    add(f"final population rows by year with {col} available", "; ".join(f"{y}: {final_rows_by_year[col][y]}" for y in sorted(years)))
    add(f"SUV/car group rows with {col} available", "; ".join(f"{g}: {final_groups[col][g]}" for g in ("SUV-involved", "regular-car-involved")))

for col in TYPE_COLS:
    add(f"{col}: missing/unknown/default rows among all dated rows", missing_type[col])
    add(f"{col}: count by observed target-selected code", "; ".join(
        f"{code}={n}" for (c, code), n in sorted(type_code_counts.items(), key=lambda x: (-x[1], x[0][1]))
        if c == col and (SUV_RE.search(code) or CAR_RE.search(code))
    ) or "none")

for col in OUTCOME_COLS:
    add(f"{col}: missing rows among eligible crash rows", missing_outcome[col])
    add(f"{col}: missing rows by year among eligible crash rows", "; ".join(f"{y}: {missing_outcome_by_year[col][y]}" for y in sorted(years)))

for index, value in enumerate(["SUV code rule: contains SUV or SPORT UTILITY, or equals standalone SUBN; regular-car rule: contains SEDAN, COUPE, HATCHBACK, or equals 2 DR/2DR/4 DR/4DR; ambiguous and generic labels are not selected"], 1):
    add(f"classification rule note {index}", value)

for plan_id, outcome_col in ((1, "number_of_persons_injured"), (2, "number_of_persons_killed"), (3, "number_of_persons_injured")):
    plan_facts = [
        (fact, value) for fact, value in facts
        if not any(col in fact for col in OUTCOME_COLS) or outcome_col in fact
    ]
    with open(f"./out/check_{plan_id}.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(plan_facts)

print("\n".join(f"{fact}: {value}" for fact, value in facts))
