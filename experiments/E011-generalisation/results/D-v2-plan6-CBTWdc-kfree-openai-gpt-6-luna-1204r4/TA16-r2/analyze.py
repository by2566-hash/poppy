from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]


def load_final_population():
    con = duckdb.connect()
    columns = ", ".join(FACTORS)
    frame = con.execute(
        f"SELECT crash_date, {columns} FROM read_parquet(?)",
        [str(ROOT / "data" / "crashes.parquet")],
    ).df()
    frame["crash_date"] = pd.to_datetime(frame["crash_date"])
    frame["year"] = frame["crash_date"].dt.year
    frame = frame.loc[frame["year"].between(2013, 2025)].copy()
    normalized = frame[FACTORS].apply(
        lambda column: column.fillna("").astype(str).str.strip().str.casefold()
    )
    frame["alcohol_recorded"] = normalized.eq("alcohol involvement").any(axis=1)
    yearly = frame.groupby("year").agg(
        total_crash_records=("alcohol_recorded", "size"),
        alcohol_recorded_crash_records=("alcohol_recorded", "sum"),
    )
    yearly["alcohol_recorded_share_percent"] = (
        100 * yearly["alcohol_recorded_crash_records"] / yearly["total_crash_records"]
    )
    return yearly.reset_index()


def main():
    yearly = load_final_population()
    years = yearly["year"]

    values1 = yearly.rename(
        columns={
            "year": "year",
            "total_crash_records": "annual_denominator_crash_records",
            "alcohol_recorded_crash_records": "alcohol_recorded_crash_count",
            "alcohol_recorded_share_percent": "alcohol_recorded_share_percent",
        }
    )[["year", "annual_denominator_crash_records", "alcohol_recorded_crash_count"]]
    values1.to_csv(OUT / "values_1.csv", index=False)

    fig, ax = plt.subplots(figsize=(10, 5.7))
    ax.plot(years, yearly["alcohol_recorded_crash_records"], color="#b94a48", marker="o", linewidth=2.5)
    ax.set_title("Annual count of NYC crash records with alcohol involvement recorded", fontsize=14, pad=30)
    ax.text(
        0.5,
        1.015,
        "All reported crash records, one row per crash; complete calendar years 2013–2025. Factor labels do not establish causation; missing/Unspecified factors remain included.",
        transform=ax.transAxes,
        ha="center",
        va="bottom",
        fontsize=8.5,
        wrap=True,
    )
    ax.set_xlabel("Calendar year")
    ax.set_ylabel("Crash records with Alcohol Involvement recorded")
    ax.set_xticks(years)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    values2 = yearly.rename(
        columns={
            "year": "year",
            "total_crash_records": "denominator_all_crash_records",
            "alcohol_recorded_crash_records": "numerator_alcohol_recorded_crash_records",
            "alcohol_recorded_share_percent": "alcohol_recorded_share_percent",
        }
    )
    values2.to_csv(OUT / "values_2.csv", index=False)

    fig, ax = plt.subplots(figsize=(10, 5.7))
    ax.plot(years, yearly["alcohol_recorded_share_percent"], color="#286b8e", marker="o", linewidth=2.5)
    ax.set_title("Share of NYC crash records with alcohol involvement recorded", fontsize=14, pad=30)
    ax.text(
        0.5,
        1.015,
        "Numerator: any of five contributing-factor fields says Alcohol Involvement; denominator: all reported crash records. Complete years 2013–2025; factor labels do not establish causation and unknowns remain in the denominator.",
        transform=ax.transAxes,
        ha="center",
        va="bottom",
        fontsize=8.5,
        wrap=True,
    )
    ax.set_xlabel("Calendar year")
    ax.set_ylabel("Percent of all crash records")
    ax.set_xticks(years)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
