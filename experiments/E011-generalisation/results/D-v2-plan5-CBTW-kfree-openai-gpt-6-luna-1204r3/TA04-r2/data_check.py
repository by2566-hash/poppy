import csv
from pathlib import Path

import duckdb


DATA = "data/crashes.parquet"
OUT = Path("out")
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
START_YEAR, END_YEAR = 2013, 2025
TARGET = "Driver Inattention/Distraction"
UNKNOWN = {"", "unknown", "unspecified", "not known", "not stated", "n/a", "na", "none"}
IMPOSSIBLE = {"1", "80"}


def main():
    con = duckdb.connect()
    rel = "read_parquet(?)"
    years_filter = "EXTRACT(year FROM crash_date) BETWEEN ? AND ?"
    factor_array = "[" + ", ".join(FACTORS) + "]"

    year_rows = con.execute(
        f"SELECT EXTRACT(year FROM crash_date)::INT AS y, MIN(crash_date), MAX(crash_date), COUNT(*) "
        f"FROM {rel} WHERE crash_date IS NOT NULL GROUP BY 1 ORDER BY 1",
        [DATA],
    ).fetchall()
    null_dates = con.execute(f"SELECT COUNT(*) FROM {rel} WHERE crash_date IS NULL", [DATA]).fetchone()[0]
    partial = [row for row in year_rows if row[0] < START_YEAR or row[0] > END_YEAR]

    scoped = con.execute(
        f"SELECT EXTRACT(year FROM crash_date)::INT AS y, {', '.join(FACTORS)} "
        f"FROM {rel} WHERE {years_filter}",
        [DATA, START_YEAR, END_YEAR],
    ).df()
    for col in FACTORS:
        s = scoped[col]
        norm = s.fillna("").astype(str).str.strip().str.lower()
        scoped[f"__missing_{col}"] = norm.isin(UNKNOWN | IMPOSSIBLE)
        scoped[f"__unspecified_{col}"] = norm.eq("unspecified")
        scoped[f"__impossible_{col}"] = norm.isin(IMPOSSIBLE)
        scoped[f"__target_{col}"] = s.fillna("").astype(str).str.strip().str.lower().eq(TARGET.lower())
        scoped[f"__usable_{col}"] = ~scoped[f"__missing_{col}"]
    scoped["__usable_any"] = scoped[[f"__usable_{c}" for c in FACTORS]].any(axis=1)
    scoped["__target_any"] = scoped[[f"__target_{c}" for c in FACTORS]].any(axis=1)

    years = list(range(START_YEAR, END_YEAR + 1))
    outputs = {}
    for option_id in (1, 2, 3):
        facts = []

        def add(fact, value):
            facts.append({"fact": fact, "value": str(value)})

        add("check_scope", f"Crash rows with non-NULL crash_date in complete years {START_YEAR}-{END_YEAR}; factors checked before factor filters")
        add("years_in_plan", f"{START_YEAR}-{END_YEAR}")
        add("crash_date_coverage_min_max", f"{year_rows[0][1]} to {year_rows[-1][2]}")
        add("crash_date_missing_rows_excluded", null_dates)
        add("factor_values_treated_as_impossible", "1, 80 (observed values not matching factor labels)")
        add("factor_unknown_or_default_values_observed", "Unspecified; NULL values also occur")
        for y, first, last, n in year_rows:
            if y in years:
                add(f"crash_rows_{y}", n)
        for y, first, last, n in partial:
            add(f"partial_year_excluded_{y}", f"{first} to {last}; {n} rows; excluded as incomplete calendar year")

        base_n = len(scoped)
        if option_id in (1, 2):
            denominator_mask = scoped["y"].isin(years)
            population_label = "all crash rows"
        else:
            denominator_mask = scoped["__usable_any"]
            population_label = "crash rows with at least one usable factor"
        add(f"option_{option_id}_population_rows_{START_YEAR}_{END_YEAR}", int(denominator_mask.sum()))
        add(f"option_{option_id}_population_definition", population_label)

        for y in years:
            yr = scoped[scoped["y"].eq(y)]
            pop = yr if option_id in (1, 2) else yr[yr["__usable_any"]]
            add(f"option_{option_id}_population_rows_{y}", len(pop))
            add(f"option_{option_id}_base_crash_rows_{y}", len(yr))
            if option_id == 3:
                dropped = len(yr) - len(pop)
                add(f"option_{option_id}_no_usable_factor_rows_excluded_{y}", dropped)
                add(f"option_{option_id}_no_usable_factor_share_excluded_{y}", f"{dropped}/{len(yr)} = {dropped / len(yr):.6%}" if len(yr) else "undefined")

        for col in FACTORS:
            missing = scoped[f"__missing_{col}"]
            n_missing = int(missing.sum())
            add(f"{col}_missing_or_impossible_rows_{START_YEAR}_{END_YEAR}", n_missing)
            add(f"{col}_missing_or_impossible_share_{START_YEAR}_{END_YEAR}", f"{n_missing / base_n:.6%}")
            unspecified = int(scoped[f"__unspecified_{col}"].sum())
            add(f"{col}_Unspecified_default_rows_{START_YEAR}_{END_YEAR}", unspecified)
            impossible = int(scoped[f"__impossible_{col}"].sum())
            add(f"{col}_impossible_code_rows_{START_YEAR}_{END_YEAR}", impossible)
            target = int(scoped[f"__target_{col}"].sum())
            add(f"{col}_selected_target_rows_{START_YEAR}_{END_YEAR}", target)
            for y in years:
                yr = scoped[scoped["y"].eq(y)]
                miss_n = int(yr[f"__missing_{col}"].sum())
                add(f"{col}_missing_or_impossible_share_{y}", f"{miss_n}/{len(yr)} = {miss_n / len(yr):.6%}" if len(yr) else "undefined")
                add(f"{col}_Unspecified_default_rows_{y}", int(yr[f"__unspecified_{col}"].sum()))
                add(f"{col}_impossible_code_rows_{y}", int(yr[f"__impossible_{col}"].sum()))
                add(f"{col}_selected_target_rows_{y}", int(yr[f"__target_{col}"].sum()))

        all_target = int(scoped["__target_any"].sum())
        add(f"option_{option_id}_crashes_with_target_factor_{START_YEAR}_{END_YEAR}", all_target)
        for y in years:
            yr = scoped[scoped["y"].eq(y)]
            add(f"option_{option_id}_crashes_with_target_factor_{y}", int(yr["__target_any"].sum()))
            if option_id == 3:
                add(f"option_{option_id}_usable_factor_population_{y}", int(yr["__usable_any"].sum()))
        add("outcome_sums", "Not applicable: no injury or death column is used or summed in this plan")
        outputs[option_id] = facts

    for option_id, facts in outputs.items():
        with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["fact", "value"])
            writer.writeheader()
            writer.writerows(facts)


if __name__ == "__main__":
    main()
