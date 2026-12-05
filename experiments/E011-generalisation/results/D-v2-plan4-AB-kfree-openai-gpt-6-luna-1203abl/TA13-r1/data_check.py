import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
UNKNOWN_WORDS = {"unknown", "unk", "unspecified", "not known", "not recorded", "n/a", "na", "none", "?"}


def save_check(plan_id, facts):
    pd.DataFrame(facts, columns=["fact", "value"]).to_csv(OUT / f"check_{plan_id}.csv", index=False)


def run(plan_id):
    con = duckdb.connect()
    # Restrict the read to the columns used to define the two planned populations,
    # ZIP grouping, or the missing-value audit of summed outcomes.
    columns = "crash_date, zip_code"
    if plan_id == 2:
        columns += ", number_of_persons_injured, number_of_persons_killed"
    df = con.execute(f"SELECT {columns} FROM read_parquet(?)", [str(DATA)]).df()
    facts = []
    dates = pd.to_datetime(df["crash_date"], errors="coerce")
    missing_dates = int(dates.isna().sum())
    valid_dates = dates.dropna()
    if valid_dates.empty:
        raise ValueError("No usable crash_date values")
    first_year, last_year = int(valid_dates.dt.year.min()), int(valid_dates.dt.year.max())
    in_years = dates.notna()
    facts.append(("population_definition", "rows with a nonmissing, parseable crash_date in all represented calendar years"))
    facts.append(("rows_with_missing_or_unparseable_crash_date_excluded", missing_dates))
    facts.append(("first_crash_date", valid_dates.min().date().isoformat()))
    facts.append(("last_crash_date", valid_dates.max().date().isoformat()))
    facts.append(("first_calendar_year", first_year))
    facts.append(("last_calendar_year", last_year))
    facts.append(("total_dated_rows_across_plan_years_before_zip_quality_filter", int(in_years.sum())))
    yearly = dates[in_years].dt.year.value_counts().sort_index()
    for year, count in yearly.items():
        facts.append((f"population_rows_in_{int(year)}", int(count)))
    for year in range(first_year, last_year + 1):
        year_dates = valid_dates[valid_dates.dt.year == year]
        if year_dates.empty:
            facts.append((f"coverage_in_{year}", "no dated rows"))
            continue
        start = year_dates.min().date().isoformat()
        end = year_dates.max().date().isoformat()
        facts.append((f"coverage_in_{year}", f"{start} through {end}"))
        if year == first_year or year == last_year:
            full_start, full_end = f"{year}-01-01", f"{year}-12-31"
            facts.append((f"partial_year_{year}", bool(start > full_start or end < full_end)))

    zip_values = df.loc[in_years, "zip_code"]
    as_text = zip_values.astype("string").str.strip()
    lowered = as_text.str.lower()
    null_mask = zip_values.isna()
    blank_mask = as_text.eq("").fillna(False)
    unknown_mask = lowered.isin(UNKNOWN_WORDS).fillna(False)
    # ZIP is used as a postal-code group: accept exactly five digits, while
    # checking zero/default codes separately.
    format_mask = as_text.str.fullmatch(r"\d{5}").fillna(False)
    default_mask = as_text.isin(["0", "00000", "99999"]).fillna(False)
    invalid_mask = ~(null_mask | blank_mask | unknown_mask | (format_mask & ~default_mask))
    usable_mask = format_mask & ~default_mask
    final_base_mask = in_years & usable_mask
    facts.append(("total_rows_with_usable_zip_across_plan_years", int(final_base_mask.sum())))
    for year in range(first_year, last_year + 1):
        year_count = int((final_base_mask & dates.dt.year.eq(year)).sum())
        facts.append((f"rows_with_usable_zip_in_{year}", year_count))
    facts.extend([
        ("zip_rows_missing_NULL", int(null_mask.sum())),
        ("zip_rows_missing_blank", int(blank_mask.sum())),
        ("zip_rows_with_unknown_word", int(unknown_mask.sum())),
        ("zip_rows_with_non_five_digit_or_non_numeric_value", int((~format_mask & ~null_mask & ~blank_mask & ~unknown_mask).sum())),
        ("zip_rows_at_default_codes_0_00000_99999", int(default_mask.sum())),
        ("zip_rows_with_unusable_zip_any_category", int((~usable_mask).sum())),
        ("zip_rows_with_usable_five_digit_zip", int(usable_mask.sum())),
        ("zip_usable_group_count", int(as_text[usable_mask].nunique())),
    ])
    # Report concentrations for suspicious values without exposing outcome values.
    suspicious = as_text[~usable_mask].fillna("<NULL>").value_counts(dropna=False)
    for value, count in suspicious.items():
        label = str(value).replace("\n", " ")[:80]
        facts.append((f"unusable_zip_value_count_{label}", int(count)))

    if plan_id == 2:
        for col in ("number_of_persons_injured", "number_of_persons_killed"):
            facts.append((f"{col}_missing_among_dated_rows_with_usable_zip", int(df.loc[final_base_mask, col].isna().sum())))
        complete_outcomes = df["number_of_persons_injured"].notna() & df["number_of_persons_killed"].notna()
        facts.append(("rows_missing_either_summed_person_outcome_among_dated_rows_with_usable_zip", int((final_base_mask & ~complete_outcomes).sum())))
        final_mask = final_base_mask & complete_outcomes
        facts.append(("rows_with_usable_zip_and_complete_outcomes_across_plan_years", int(final_mask.sum())))
        for year in range(first_year, last_year + 1):
            facts.append((f"final_population_rows_in_{year}", int((final_mask & dates.dt.year.eq(year)).sum())))

    save_check(plan_id, facts)
    con.close()


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    run(1)
    run(2)
