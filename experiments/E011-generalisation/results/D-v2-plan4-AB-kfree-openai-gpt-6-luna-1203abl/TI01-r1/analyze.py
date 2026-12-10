from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
START_YEAR = 2013
END_YEAR = 2025
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
OUTCOME_COLUMNS = ["number_of_persons_injured", "number_of_persons_killed"]
PRIVATE_CODES = {
    "SEDAN",
    "STATION WAGON/SPORT UTILITY VEHICLE",
    "PASSENGER VEHICLE",
    "SPORT UTILITY / STATION WAGON",
    "2 DR SEDAN",
    "4 DR SEDAN",
    "CONVERTIBLE",
}


def main() -> None:
    selected = ["crash_date", *VEHICLE_COLUMNS, *OUTCOME_COLUMNS]
    sql = (
        f"SELECT {', '.join(selected)} FROM read_parquet(?) "
        "WHERE crash_date >= DATE '2013-01-01' "
        "AND crash_date < DATE '2026-01-01'"
    )
    frame = duckdb.connect().execute(sql, [str(ROOT / "data/crashes.parquet")]).df()
    frame["year"] = pd.to_datetime(frame["crash_date"]).dt.year
    cleaned = frame[VEHICLE_COLUMNS].fillna("").apply(
        lambda column: column.astype(str).str.strip().str.upper()
    )
    taxi_rows = cleaned.eq("TAXI").any(axis=1)
    private_rows = cleaned.isin(PRIVATE_CODES).any(axis=1)
    outcomes_present = frame[OUTCOME_COLUMNS].notna().all(axis=1)
    frame["has_outcome"] = outcomes_present
    frame["any_harm"] = (
        frame["number_of_persons_injured"].fillna(0).gt(0)
        | frame["number_of_persons_killed"].fillna(0).gt(0)
    )
    frame["casualties"] = frame["number_of_persons_injured"].fillna(0) + frame[
        "number_of_persons_killed"
    ].fillna(0)

    groups = {
        "Taxi-coded": taxi_rows,
        "Private-car proxy": private_rows,
    }
    for option_id in (1, 2):
        records = []
        for group_name, membership in groups.items():
            group = frame.loc[membership & outcomes_present]
            for year in range(START_YEAR, END_YEAR + 1):
                annual = group.loc[group["year"].eq(year)]
                denominator = len(annual)
                if option_id == 1:
                    numerator = int(annual["any_harm"].sum())
                    value = 100 * numerator / denominator if denominator else float("nan")
                    metric = "percent of crash rows with any injury or death"
                else:
                    numerator = int(annual["casualties"].sum())
                    value = numerator / denominator if denominator else float("nan")
                    metric = "mean injured plus killed persons per crash row"
                records.append(
                    {
                        "year": year,
                        "vehicle_group": group_name,
                        "numerator": numerator,
                        "denominator_crash_rows": denominator,
                        "value": value,
                        "metric": metric,
                    }
                )

        values = pd.DataFrame.from_records(records)
        values.to_csv(OUT / f"values_{option_id}.csv", index=False, float_format="%.8f")
        draw_chart(values, option_id)


def draw_chart(values: pd.DataFrame, option_id: int) -> None:
    fig, ax = plt.subplots(figsize=(12, 6.5))
    colors = {"Taxi-coded": "#0072B2", "Private-car proxy": "#D55E00"}
    for group_name in ("Taxi-coded", "Private-car proxy"):
        series = values.loc[values["vehicle_group"].eq(group_name)]
        ax.plot(
            series["year"],
            series["value"],
            marker="o",
            linewidth=2.2,
            markersize=4.5,
            color=colors[group_name],
            label=group_name,
        )

    ax.set_xticks(range(START_YEAR, END_YEAR + 1))
    ax.set_xticklabels([str(year) for year in range(START_YEAR, END_YEAR + 1)])
    ax.set_xlabel("Crash year")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False, ncol=2, loc="best")
    if option_id == 1:
        ax.set_ylabel("Crash rows with ≥1 person injured or killed (%)")
        ax.set_ylim(0, 60)
        title = (
            "Share of NYC taxi-coded and private-car-proxy crash rows with injury or death, 2013–2025"
        )
    else:
        ax.set_ylabel("Persons injured + killed per crash row")
        ax.set_ylim(0, 0.8)
        title = (
            "Mean injured + killed persons per NYC taxi-coded and private-car-proxy crash row, 2013–2025"
        )
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold", pad=18)
    fig.text(
        0.01,
        0.015,
        "No trip or mileage exposure: vehicle-code proxies, with one crash possibly in both groups. "
        "Only rows with both person-injury and person-killed counts are included.",
        ha="left",
        fontsize=9,
        color="#444444",
    )
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
