from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
YEARS = list(range(2013, 2026))
GROUPS = ["SUV-coded", "Regular passenger-car-coded"]


def normalized(value):
    if pd.isna(value):
        return ""
    return " ".join(str(value).strip().upper().split())


def is_suv(value):
    text = normalized(value)
    return "SUV" in text or "SPORT UTILITY" in text


def is_regular_car(value):
    text = normalized(value)
    return "PASSENGER VEHICLE" in text or "SEDAN" in text or text == "CAR"


def load_population():
    columns = [
        "crash_date",
        *TYPE_COLUMNS,
        "number_of_persons_injured",
        "number_of_persons_killed",
    ]
    quoted = ", ".join(f'"{column}"' for column in columns)
    df = duckdb.sql(f"SELECT {quoted} FROM read_parquet('{PARQUET.as_posix()}')").df()
    df["crash_date"] = pd.to_datetime(df["crash_date"], errors="coerce")
    df["year"] = df["crash_date"].dt.year
    df = df[df["year"].between(2013, 2025)].copy()

    df["SUV-coded"] = pd.DataFrame({column: df[column].map(is_suv) for column in TYPE_COLUMNS}).any(axis=1)
    df["Regular passenger-car-coded"] = pd.DataFrame(
        {column: df[column].map(is_regular_car) for column in TYPE_COLUMNS}
    ).any(axis=1)
    return df


def make_values(df):
    rows_share = []
    rows_mean_injured = []
    rows_death_share = []
    for group in GROUPS:
        group_rows = df[df[group]]
        for year in YEARS:
            annual = group_rows[group_rows["year"] == year]
            both_present = annual[
                annual[["number_of_persons_injured", "number_of_persons_killed"]]
                .notna()
                .all(axis=1)
            ]
            any_harm = (
                (both_present["number_of_persons_injured"] > 0)
                | (both_present["number_of_persons_killed"] > 0)
            )
            rows_share.append(
                {
                    "year": year,
                    "group": group,
                    "crashes_denominator": len(both_present),
                    "crashes_with_injury_or_death": int(any_harm.sum()),
                    "share_with_injury_or_death_pct": 100 * float(any_harm.mean()) if len(both_present) else float("nan"),
                }
            )

            injured_known = annual[annual["number_of_persons_injured"].notna()]
            injured_total = float(injured_known["number_of_persons_injured"].sum())
            rows_mean_injured.append(
                {
                    "year": year,
                    "group": group,
                    "crashes_denominator": len(injured_known),
                    "persons_injured_total": int(injured_total),
                    "mean_persons_injured_per_crash": injured_total / len(injured_known) if len(injured_known) else float("nan"),
                }
            )

            death_known = annual[annual["number_of_persons_killed"].notna()]
            has_death = death_known["number_of_persons_killed"] > 0
            rows_death_share.append(
                {
                    "year": year,
                    "group": group,
                    "crashes_denominator": len(death_known),
                    "crashes_with_death": int(has_death.sum()),
                    "share_with_death_pct": 100 * float(has_death.mean()) if len(death_known) else float("nan"),
                }
            )
    return pd.DataFrame(rows_share), pd.DataFrame(rows_mean_injured), pd.DataFrame(rows_death_share)


def plot_chart(values, measure_column, title, subtitle, ylabel, output):
    colors = {"SUV-coded": "#d97706", "Regular passenger-car-coded": "#2563eb"}
    fig, ax = plt.subplots(figsize=(11, 6.3))
    for group in GROUPS:
        series = values[values["group"] == group]
        ax.plot(
            series["year"],
            series[measure_column],
            marker="o",
            linewidth=2.4,
            markersize=5,
            color=colors[group],
            label=group,
        )
    ax.set_title(title, loc="left", fontsize=14, fontweight="bold", pad=28)
    ax.text(0, 1.025, subtitle, transform=ax.transAxes, fontsize=9, color="#4b5563", va="bottom")
    ax.set_xlabel("Calendar year")
    ax.set_ylabel(ylabel)
    ax.set_ylim(bottom=0)
    ax.set_xticks(YEARS)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False, loc="best")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(output, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    df = load_population()
    share_values, mean_values, death_values = make_values(df)
    share_values.to_csv(OUT / "values_1.csv", index=False)
    mean_values.to_csv(OUT / "values_2.csv", index=False)
    death_values.to_csv(OUT / "values_3.csv", index=False)

    plot_chart(
        share_values,
        "share_with_injury_or_death_pct",
        "Injury-or-death crash share by vehicle involvement | NYC, 2013–2025",
        "Crash-level association, not per-vehicle risk; groups may overlap and SUV codes include station wagons.",
        "Crashes with ≥1 person injured or killed (%)",
        OUT / "option_1.png",
    )
    plot_chart(
        mean_values,
        "mean_persons_injured_per_crash",
        "Mean persons injured per crash by vehicle involvement | NYC, 2013–2025",
        "Crash-level average, not per-vehicle risk; groups may overlap and SUV codes include station wagons.",
        "Persons injured per crash",
        OUT / "option_2.png",
    )
    plot_chart(
        death_values,
        "share_with_death_pct",
        "Fatal-crash share by vehicle involvement | NYC, 2013–2025",
        "Crash-level association, not per-vehicle risk; groups may overlap and SUV codes include station wagons.",
        "Crashes with ≥1 person killed (%)",
        OUT / "option_3.png",
    )

    print("Option 1 latest annual values:")
    print(share_values[share_values["year"] == 2025].to_string(index=False))
    print("Option 1 2013 and 2025 values:")
    print(share_values[share_values["year"].isin([2013, 2025])].to_string(index=False))
    print("Option 2 latest annual values:")
    print(mean_values[mean_values["year"] == 2025].to_string(index=False))
    print("Option 2 2013 and 2025 values:")
    print(mean_values[mean_values["year"].isin([2013, 2025])].to_string(index=False))
    print("Option 3 latest annual values:")
    print(death_values[death_values["year"] == 2025].to_string(index=False))
    print("Option 3 2013 and 2025 values:")
    print(death_values[death_values["year"].isin([2013, 2025])].to_string(index=False))
    print("Final-year denominator ranges by group:")
    for values in (share_values, mean_values, death_values):
        for group in GROUPS:
            annual = values[values["group"] == group].sort_values("year").reset_index(drop=True)
            deltas = annual["crashes_denominator"].diff()
            ix = deltas.abs().idxmax()
            record = annual.iloc[ix]
            prev = annual.iloc[ix - 1]
            print(
                f"{group}: largest adjacent change {int(prev['year'])}-{int(record['year'])}: "
                f"{int(prev['crashes_denominator'])} to {int(record['crashes_denominator'])} "
                f"({int(record['crashes_denominator'] - prev['crashes_denominator']):+d})"
            )
    print("Complete-year rows in neither category:", int((~(df["SUV-coded"] | df["Regular passenger-car-coded"])).sum()))
    print("Complete-year category overlap rows:", int((df["SUV-coded"] & df["Regular passenger-car-coded"]).sum()))
    print("Wrote values_1.csv, values_2.csv, values_3.csv, option_1.png, option_2.png, option_3.png")


if __name__ == "__main__":
    main()
