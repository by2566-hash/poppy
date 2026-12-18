from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
YEARS = list(range(2013, 2026))
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]


def make_data():
    cols = ["crash_date", "number_of_persons_killed", *TYPE_COLUMNS]
    df = duckdb.connect().execute(
        f"SELECT {', '.join(cols)} FROM read_parquet(?)", [str(PARQUET)]
    ).df()
    df["year"] = pd.to_datetime(df["crash_date"]).dt.year
    df = df[df["year"].isin(YEARS)].copy()
    truck_fields = []
    for col in TYPE_COLUMNS:
        truck_fields.append(
            df[col].astype("string").str.strip().str.contains("truck", case=False, regex=False, na=False)
        )
    df["truck_involved"] = pd.concat(truck_fields, axis=1).any(axis=1)
    df["persons_killed"] = pd.to_numeric(df["number_of_persons_killed"], errors="coerce")
    df.loc[df["persons_killed"] < 0, "persons_killed"] = pd.NA
    df["fatal_crash"] = df["persons_killed"].gt(0)
    return df


def save_line(data, x, y, title, ylabel, footnote, output, percent=False):
    fig, ax = plt.subplots(figsize=(10, 5.8))
    ax.plot(data[x], data[y], marker="o", linewidth=2.2, color="#176B87")
    ax.set_xticks(data[x])
    ax.tick_params(axis="x", rotation=45)
    ax.set_ylabel(ylabel)
    ax.set_xlabel("Crash year")
    ax.set_title(title, loc="left", fontsize=14, weight="bold", pad=16)
    ax.grid(axis="y", alpha=0.25)
    if percent:
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda value, _: f"{value:.0f}%"))
    fig.text(0.01, 0.01, footnote, ha="left", va="bottom", fontsize=8, color="#444444", wrap=True)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(OUT / output, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    df = make_data()

    fatal_truck = (
        df.loc[df["fatal_crash"] & df["truck_involved"]]
        .groupby("year").size().reindex(YEARS, fill_value=0).rename("fatal_truck_crashes")
    )
    val1 = fatal_truck.rename_axis("year").reset_index()
    val1.to_csv(OUT / "values_1.csv", index=False)
    save_line(
        val1, "year", "fatal_truck_crashes",
        "Truck-coded crashes with at least one reported death",
        "Number of crashes",
        "NYC police-reported crashes, 2013–2025. Truck-coded means any of five vehicle-type fields explicitly contains 'truck'; no exposure adjustment.",
        "option_1.png",
    )

    fatal = df.loc[df["fatal_crash"]]
    numerator = fatal.loc[fatal["truck_involved"]].groupby("year").size().reindex(YEARS, fill_value=0)
    denominator = fatal.groupby("year").size().reindex(YEARS, fill_value=0)
    val2 = pd.DataFrame({
        "year": YEARS,
        "truck_involved_fatal_crashes": numerator.to_numpy(),
        "all_fatal_crashes": denominator.to_numpy(),
    })
    val2["share_percent"] = val2["truck_involved_fatal_crashes"] / val2["all_fatal_crashes"] * 100
    val2.to_csv(OUT / "values_2.csv", index=False)
    save_line(
        val2, "year", "share_percent",
        "Share of reported fatal crashes involving a truck-coded vehicle",
        "Share of fatal crashes",
        "NYC police-reported crashes, 2013–2025. Truck-coded means any of five vehicle-type fields explicitly contains 'truck'; share is among fatal crashes, not exposure-adjusted risk.",
        "option_2.png", percent=True,
    )

    truck = df.loc[df["truck_involved"] & df["persons_killed"].notna()]
    deaths = truck.groupby("year")["persons_killed"].sum().reindex(YEARS, fill_value=0)
    val3 = pd.DataFrame({
        "year": YEARS,
        "reported_persons_killed": deaths.to_numpy(),
    })
    val3.to_csv(OUT / "values_3.csv", index=False)
    fig, ax = plt.subplots(figsize=(10, 5.8))
    ax.bar(val3["year"], val3["reported_persons_killed"], color="#D27B36", width=0.72)
    ax.set_xticks(val3["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Reported persons killed")
    ax.set_title("Reported deaths in truck-coded crashes", loc="left", fontsize=14, weight="bold", pad=16)
    ax.grid(axis="y", alpha=0.25)
    fig.text(
        0.01, 0.01,
        "NYC police-reported crashes, 2013–2025. Truck-coded means any of five vehicle-type fields explicitly contains 'truck'; 3 truck-coded rows with missing/impossible death counts are excluded.",
        ha="left", va="bottom", fontsize=8, color="#444444", wrap=True,
    )
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(OUT / "option_3.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
