import json
from pathlib import Path

import duckdb
import pandas as pd


OUT = Path("out")
PARQUET = "data/crashes.parquet"
con = duckdb.connect()

results = {}
for option_id in (1, 2, 3):
    # Load only the columns used by this framing's plan.
    outcome_columns = {
        1: [],
        2: ["number_of_persons_killed"],
        3: ["number_of_persons_injured", "number_of_persons_killed"],
    }[option_id]
    selected_columns = ["CAST(crash_date AS DATE) AS crash_date",
                        "CAST(zip_code AS VARCHAR) AS zip_code"] + outcome_columns
    base = con.execute(
        f"SELECT {', '.join(selected_columns)} FROM read_parquet('{PARQUET}')"
    ).df()
    base["crash_date"] = pd.to_datetime(base["crash_date"]).dt.date
    base["year"] = pd.to_datetime(base["crash_date"]).dt.year
    base["zip_clean"] = base["zip_code"].fillna("").str.strip()
    unknown = {"", "UNKNOWN", "UNK", "N/A", "NA", "NULL", "NONE", "NOT KNOWN"}
    base["zip_missing"] = base["zip_clean"].str.upper().isin(unknown)
    base["zip_default"] = base["zip_clean"].isin({"00000", "99999"})
    base["zip_invalid"] = (~base["zip_missing"] & ~base["zip_default"] &
                           ~base["zip_clean"].str.fullmatch(r"\d{5}", na=False))
    base["zip_usable"] = ~(base["zip_missing"] | base["zip_default"] | base["zip_invalid"])
    for column in outcome_columns:
        base[f"{column}_missing"] = base[column].isna()

    records = []

    def fact(name, value):
        records.append({"fact": name, "value": str(value)})

    years = sorted(int(y) for y in base["year"].dropna().unique())
    first_date = base["crash_date"].min()
    last_date = base["crash_date"].max()
    fact("file_years", ",".join(map(str, years)))
    fact("file_first_crash_date", first_date.isoformat())
    fact("file_last_crash_date", last_date.isoformat())

    # Keep only complete boundary calendar years, based on observed date bounds.
    complete_years = []
    partial_years = []
    for year in years:
        year_rows = base[base["year"] == year]
        start = pd.Timestamp(year=year, month=1, day=1).date()
        end = pd.Timestamp(year=year, month=12, day=31).date()
        lo, hi = year_rows["crash_date"].min(), year_rows["crash_date"].max()
        is_partial = lo > start or hi < end
        if is_partial:
            partial_years.append(year)
        else:
            complete_years.append(year)
        fact(f"year_{year}_coverage", f"first={lo}; last={hi}; "
             f"{'partial boundary' if is_partial and year in (years[0], years[-1]) else ('date bounds incomplete' if is_partial else 'date bounds span full calendar year')}")
    fact("partial_boundary_years", ",".join(str(y) for y in partial_years if y in (years[0], years[-1])) or "none")
    fact("complete_calendar_years", ",".join(map(str, complete_years)) or "none")
    selected = base[base["year"].isin(complete_years)]

    # The ZIP filter is assessed before applying it, so excluded values are visible.
    fact("zip_missing_rows_before_zip_filter", int(selected["zip_missing"].sum()))
    fact("zip_placeholder_default_rows_before_zip_filter", int(selected["zip_default"].sum()))
    fact("zip_invalid_rows_before_zip_filter", int(selected["zip_invalid"].sum()))
    fact("zip_unusable_rows_before_zip_filter", int((~selected["zip_usable"]).sum()))
    fact("zip_usable_rows", int(selected["zip_usable"].sum()))
    fact("zip_missing_share_of_candidate_rows",
         f"{selected['zip_missing'].sum() / len(selected):.6%}")
    fact("usable_distinct_zip_codes", int(selected.loc[selected["zip_usable"], "zip_clean"].nunique()))

    for column in outcome_columns:
        missing = f"{column}_missing"
        fact(f"{column}_missing_rows_before_outcome_filter",
             int(selected[missing].sum()))
        fact(f"{column}_missing_rows_after_zip_filter",
             int((selected["zip_usable"] & selected[missing]).sum()))
        fact(f"{column}_nonmissing_rows_after_zip_filter",
             int((selected["zip_usable"] & ~selected[missing]).sum()))
        fact(f"{column}_missing_share_after_zip_filter",
             f"{(selected['zip_usable'] & selected[missing]).sum() / selected['zip_usable'].sum():.6%}")
    if outcome_columns:
        usable = selected[selected["zip_usable"]]
        any_missing = usable[[f"{column}_missing" for column in outcome_columns]].any(axis=1)
        fact("rows_missing_any_planned_outcome_after_zip_filter", int(any_missing.sum()))

    yearly_population = []
    yearly_candidates = []
    for year in complete_years:
        yr = selected[selected["year"] == year]
        in_population = yr[yr["zip_usable"]]
        for column in outcome_columns:
            in_population = in_population[~in_population[f"{column}_missing"]]
        fact(f"year_{year}_candidate_crash_rows", len(yr))
        fact(f"year_{year}_population_rows", len(in_population))
        yearly_population.append((year, len(in_population)))
        yearly_candidates.append(len(yr))
    fact("candidate_crash_rows_in_complete_years", sum(yearly_candidates))
    fact("population_rows_in_complete_years", sum(count for _, count in yearly_population))
    changes = [(abs(yearly_population[i][1] - yearly_population[i - 1][1]),
                yearly_population[i - 1][0], yearly_population[i][0],
                yearly_population[i - 1][1], yearly_population[i][1])
               for i in range(1, len(yearly_population))]
    largest_change = max(changes)
    fact("largest_neighboring_year_population_change",
         f"{largest_change[1]} to {largest_change[2]}: "
         f"{largest_change[3]} to {largest_change[4]} rows; "
         f"absolute change {largest_change[0]} rows")

    results[option_id] = {"records": records, "complete_years": complete_years,
                          "partial_years": partial_years}
    pd.DataFrame(records).to_csv(OUT / f"check_{option_id}.csv", index=False)

print(json.dumps({k: {"complete_years": v["complete_years"],
                      "partial_years": v["partial_years"],
                      "facts": len(v["records"])} for k, v in results.items()}, indent=2))
