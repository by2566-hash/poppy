from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
PLACEHOLDERS = {
    "", "UNKNOWN", "UNKN", "UNSPECIFIED", "NOT SPECIFIED", "NOT PROVIDED",
    "N/A", "NA", "NONE", "NULL", "MISSING", "NOT KNOWN",
}

con = duckdb.connect()
path = str(ROOT / "data" / "crashes.parquet")
columns = ", ".join(["crash_date", *VEHICLE_COLUMNS])
data = con.execute(f"SELECT {columns} FROM read_parquet(?)", [path]).df()
data["crash_date"] = pd.to_datetime(data["crash_date"], errors="coerce")
dated = data.loc[data["crash_date"].notna()].copy()
dated["year"] = dated["crash_date"].dt.year
observed_years = sorted(dated["year"].unique().tolist())
# The initial plan covers all observed years, then excludes partial boundary years
# after this check. Final annual comparisons use the remaining complete years.
years = [year for year in observed_years if year not in {dated["year"].min(), dated["year"].max()}]

def normalized(series):
    return series.astype("string").str.strip().str.upper()

normalized_fields = {column: normalized(dated[column]) for column in VEHICLE_COLUMNS}
motorcycle = pd.Series(False, index=dated.index)
for values in normalized_fields.values():
    motorcycle |= values.str.contains("MOTORCYCLE", regex=False, na=False)

annual_all = dated.groupby("year").size().to_dict()
annual_motorcycle = dated.loc[motorcycle].groupby("year").size().to_dict()
date_start = dated["crash_date"].min().date()
date_end = dated["crash_date"].max().date()

facts = []
def add(fact, value):
    facts.append({"fact": fact, "value": str(value)})

add("source_file_date_start", date_start)
add("source_file_date_end", date_end)
add("undated_crash_date_rows_unassignable_to_year", int(data["crash_date"].isna().sum()))
add("observed_calendar_years", ",".join(map(str, observed_years)))
add("final_complete_calendar_years", f"{min(years)}-{max(years)}")
for year in observed_years:
    add(f"year_{year}_observed_date_min", dated.loc[dated.year == year, "crash_date"].min().date())
    add(f"year_{year}_observed_date_max", dated.loc[dated.year == year, "crash_date"].max().date())
    year_min = dated.loc[dated.year == year, "crash_date"].min().date()
    year_max = dated.loc[dated.year == year, "crash_date"].max().date()
    is_partial = year_min != pd.Timestamp(year=year, month=1, day=1).date() or year_max != pd.Timestamp(year=year, month=12, day=31).date()
    add(f"year_{year}_boundary_partial_by_observed_date_range", "yes" if is_partial else "no")
    if year in years:
        add(f"year_{year}_all_dated_crash_rows_population", int(annual_all[year]))
        add(f"year_{year}_motorcycle_identified_crash_rows_population", int(annual_motorcycle.get(year, 0)))

for column in VEHICLE_COLUMNS:
    planned = dated.loc[dated["year"].isin(years)]
    values = normalized_fields[column].loc[planned.index]
    null_count = int(planned[column].isna().sum())
    blank_count = int((values == "").fillna(False).sum())
    placeholder_count = int(values.isin(PLACEHOLDERS - {""}).sum())
    non_descriptive_count = int(values.str.fullmatch(r"(?:[0-9]+|[-./?]+)", na=False).sum())
    add(f"{column}_missing_null_rows_before_motorcycle_filter", null_count)
    add(f"{column}_missing_blank_rows_before_motorcycle_filter", blank_count)
    add(f"{column}_unknown_or_default_placeholder_rows_before_motorcycle_filter", placeholder_count)
    add(f"{column}_numeric_or_punctuation_only_values_not_interpretable_as_vehicle_labels", non_descriptive_count)
    for token in sorted(PLACEHOLDERS - {""}):
        count = int((values == token).fillna(False).sum())
        if count:
            add(f"{column}_placeholder_{token.replace(' ', '_')}_rows_before_motorcycle_filter", count)

planned = dated.loc[dated["year"].isin(years)]
all_missing_or_placeholder = pd.Series(True, index=planned.index)
for values in normalized_fields.values():
    values = values.loc[planned.index]
    all_missing_or_placeholder &= values.isna() | values.isin(PLACEHOLDERS)
add("rows_with_all_five_vehicle_type_fields_missing_or_placeholder_before_motorcycle_filter", int(all_missing_or_placeholder.sum()))

# This also surfaces the observed categorical labels so motorcycle identification can
# be constrained to labels that actually denote motorcycles rather than guesses.
motorcycle_labels = {}
for column, values in normalized_fields.items():
    in_final_years = dated["year"].isin(years)
    for label, count in values.loc[in_final_years & values.str.contains("MOTORCYCLE", regex=False, na=False)].value_counts().items():
        motorcycle_labels[label] = motorcycle_labels.get(label, 0) + int(count)
add("motorcycle_matching_vehicle_type_labels_and_field_occurrences", " | ".join(f"{label}:{count}" for label, count in sorted(motorcycle_labels.items())))
add("motorcycle_label_rule", "case-insensitive substring MOTORCYCLE in any of the five vehicle_type_code fields")
add("invalid_vehicle_type_codes", "not classifiable from supplied schema: no authoritative allowed-code list")

for plan_id in (1, 2):
    pd.DataFrame(facts).to_csv(OUT / f"check_{plan_id}.csv", index=False)
