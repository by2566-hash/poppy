from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
OUTCOME_COLUMNS = ["number_of_persons_injured", "number_of_persons_killed"]


def normalize(value):
    if pd.isna(value):
        return ""
    return " ".join(str(value).strip().upper().split())


def is_missing_or_unknown(value):
    text = normalize(value)
    return (
        text == ""
        or text.startswith("UNK")
        or text in {"UNSPECIFIED", "NOT REPORTED", "N/A", "NA", "NULL", "NONE"}
    )


def is_suv(value):
    text = normalize(value)
    return "SUV" in text or "SPORT UTILITY" in text


def is_regular_car(value):
    text = normalize(value)
    return "PASSENGER VEHICLE" in text or "SEDAN" in text or text == "CAR"


def main():
    cols = ["crash_date", *TYPE_COLUMNS, *OUTCOME_COLUMNS]
    quoted = ", ".join(f'"{c}"' for c in cols)
    df = duckdb.sql(f"SELECT {quoted} FROM read_parquet('{PARQUET.as_posix()}')").df()
    df["crash_date"] = pd.to_datetime(df["crash_date"], errors="coerce")
    df["year"] = df["crash_date"].dt.year
    years = sorted(int(x) for x in df["year"].dropna().unique())
    complete_years = []
    for year in years:
        annual_dates = df.loc[df["year"] == year, "crash_date"]
        if annual_dates.min().month == 1 and annual_dates.min().day == 1 and annual_dates.max().month == 12 and annual_dates.max().day == 31:
            complete_years.append(year)

    suv_slots = pd.DataFrame({c: df[c].map(is_suv) for c in TYPE_COLUMNS})
    car_slots = pd.DataFrame({c: df[c].map(is_regular_car) for c in TYPE_COLUMNS})
    membership = pd.DataFrame(
        {
            "SUV-coded": suv_slots.any(axis=1),
            "Regular passenger-car-coded": car_slots.any(axis=1),
        },
        index=df.index,
    )
    df = pd.concat([df, membership], axis=1)
    relevant = df["SUV-coded"] | df["Regular passenger-car-coded"]
    rows = []

    for plan_id in (1, 2, 3):
        facts = []

        def fact(name, value):
            facts.append({"fact": name, "value": str(value)})

        fact("years_in_file", ", ".join(map(str, years)))
        fact("complete_calendar_years", ", ".join(map(str, complete_years)))
        fact("crash_date_missing_or_unparseable_rows", int(df["year"].isna().sum()))
        fact("number_of_rows_in_years", len(df))
        for year in years:
            annual = df[df["year"] == year]
            fact(f"rows_in_year_{year}", len(annual))
            start = annual["crash_date"].min().date()
            end = annual["crash_date"].max().date()
            fact(f"date_coverage_{year}", f"{start} through {end}")
            annual_relevant = annual["SUV-coded"] | annual["Regular passenger-car-coded"]
            fact(f"either_category_population_rows_{year}", int(annual_relevant.sum()))
            both_groups = annual["SUV-coded"] & annual["Regular passenger-car-coded"]
            fact(f"rows_in_both_category_groups_{year}", int(both_groups.sum()))
            fact(f"rows_in_neither_category_group_{year}", int((~annual_relevant).sum()))
            for group_name in membership.columns:
                group_rows = annual[annual[group_name]]
                fact(f"{group_name}_population_rows_{year}", len(group_rows))
                if plan_id == 1:
                    outcome_known = group_rows[OUTCOME_COLUMNS].notna().all(axis=1)
                    fact(f"{group_name}_rows_with_both_outcome_fields_present_{year}", int(outcome_known.sum()))
                elif plan_id == 3:
                    outcome_known = group_rows["number_of_persons_killed"].notna()
                    fact(f"{group_name}_rows_with_death_field_present_{year}", int(outcome_known.sum()))
                else:
                    outcome_known = group_rows["number_of_persons_injured"].notna()
                    fact(f"{group_name}_rows_with_injury_field_present_{year}", int(outcome_known.sum()))

        for col in TYPE_COLUMNS:
            missing = df[col].map(is_missing_or_unknown)
            fact(f"{col}_missing_or_unknown_rows_all_plan_years", int(missing.sum()))
            final_period = df["year"].isin(complete_years)
            fact(f"{col}_missing_or_unknown_rows_complete_years", int((missing & final_period).sum()))
            for default, predicate in (
                ("UNKNOWN_OR_UNK_VARIANT", lambda v: normalize(v).startswith("UNK")),
                ("OTHER", lambda v: normalize(v) == "OTHER"),
                ("NOT_REPORTED", lambda v: normalize(v) == "NOT REPORTED"),
                ("N_A", lambda v: normalize(v) in {"N/A", "NA"}),
            ):
                count = sum(predicate(v) for v in df[col])
                if count:
                    fact(f"{col}_default_or_unclassified_label_{default}", count)
                complete_count = sum(
                    predicate(v) and is_complete
                    for v, is_complete in zip(df[col], final_period)
                )
                if complete_count:
                    fact(f"{col}_default_or_unclassified_label_{default}_complete_years", complete_count)
            pop_missing = df.loc[relevant, col].map(is_missing_or_unknown)
            fact(f"{col}_missing_or_unknown_rows_in_category_population", int(pop_missing.sum()))
            fact(
                f"{col}_missing_or_unknown_rows_in_category_population_complete_years",
                int((missing & relevant & final_period).sum()),
            )

        for col in OUTCOME_COLUMNS:
            used_outcomes = (
                OUTCOME_COLUMNS
                if plan_id == 1
                else (["number_of_persons_killed"] if plan_id == 3 else ["number_of_persons_injured"])
            )
            if col in used_outcomes:
                rows_using = df[relevant]
                fact(f"{col}_missing_rows_in_category_population", int(rows_using[col].isna().sum()))
                fact(
                    f"{col}_missing_rows_in_category_population_complete_years",
                    int(df.loc[relevant & df["year"].isin(complete_years), col].isna().sum()),
                )
                for group_name in membership.columns:
                    group_rows = df[df[group_name]]
                    fact(f"{col}_missing_rows_in_{group_name}_population", int(group_rows[col].isna().sum()))
                    fact(
                        f"{col}_missing_rows_in_{group_name}_population_complete_years",
                        int(df.loc[df[group_name] & df["year"].isin(complete_years), col].isna().sum()),
                    )
        if plan_id == 1:
            both_known = df[OUTCOME_COLUMNS].notna().all(axis=1)
            fact("rows_missing_either_outcome_field_in_category_population", int((relevant & ~both_known).sum()))
            fact(
                "rows_missing_either_outcome_field_in_category_population_complete_years",
                int((relevant & ~both_known & df["year"].isin(complete_years)).sum()),
            )
            for group_name in membership.columns:
                fact(
                    f"rows_missing_either_outcome_field_in_{group_name}_population_complete_years",
                    int((df[group_name] & ~both_known & df["year"].isin(complete_years)).sum()),
                )

        # Retain only labels that actually determine the planned groupings.
        label_counts = {}
        for col in TYPE_COLUMNS:
            for value, count in df[col].map(normalize).value_counts(dropna=False).items():
                if value and (is_suv(value) or is_regular_car(value)):
                    label_counts[value] = label_counts.get(value, 0) + int(count)
        for label, count in sorted(label_counts.items()):
            fact(f"vehicle_type_label_frequency_{label}", count)

        pd.DataFrame(facts).to_csv(OUT / f"check_{plan_id}.csv", index=False)
        print(f"Wrote {OUT / f'check_{plan_id}.csv'}")
        print("Observed labels used in the planned groups (all plan years, across five slots):")
        print("\n".join(f"  {label}: {count}" for label, count in sorted(label_counts.items())))


if __name__ == "__main__":
    main()
