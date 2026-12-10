from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
YEARS = "BETWEEN 2013 AND 2025"
TARGET = "driver inattention/distraction"


def main() -> None:
    path = str(DATA).replace("'", "''")
    factors = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
    any_target = " OR ".join(
        f"lower(trim(coalesce(CAST(\"{col}\" AS VARCHAR), ''))) = '{TARGET}'"
        for col in factors
    )
    con = duckdb.connect()
    data = con.execute(
        f"""
        SELECT year(crash_date) AS year,
               count(*) AS population_crashes,
               count(*) FILTER (WHERE {any_target}) AS distraction_coded_crashes
        FROM read_parquet('{path}')
        WHERE crash_date IS NOT NULL AND year(crash_date) {YEARS}
        GROUP BY year ORDER BY year
        """
    ).df()
    con.close()
    data["share_percent"] = 100 * data["distraction_coded_crashes"] / data["population_crashes"]
    for option in (1, 2):
        data.to_csv(OUT / f"values_{option}.csv", index=False, float_format="%.6f")

    plt.rcParams.update({"font.size": 10, "axes.titlesize": 14, "axes.labelsize": 11})
    fig, ax = plt.subplots(figsize=(10, 5.8), layout="constrained")
    ax.plot(data["year"], data["distraction_coded_crashes"], marker="o", linewidth=2.2,
            color="#156082")
    ax.set_title("Annual crashes coded Driver Inattention/Distraction\n"
                 "Police-reported NYC motor vehicle crashes, 2013–2025", pad=36)
    ax.text(0.5, 1.015,
            "Counts only explicit contributing-factor codes; actual distraction and reporting completeness are unknown.",
            transform=ax.transAxes, ha="center", va="bottom", fontsize=9, color="#444444")
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Crash rows with the code")
    ax.set_xticks(data["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(OUT / "option_1.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 5.8), layout="constrained")
    ax.plot(data["year"], data["share_percent"], marker="o", linewidth=2.2,
            color="#a3481a")
    ax.set_title("Share of crashes coded Driver Inattention/Distraction\n"
                 "All police-reported NYC motor vehicle crash rows, 2013–2025", pad=36)
    ax.text(0.5, 1.015,
            "All dated crashes are in the denominator, including rows with no informative factor code; coding is not actual prevalence.",
            transform=ax.transAxes, ha="center", va="bottom", fontsize=9, color="#444444")
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Share of crash rows (%)")
    ax.set_xticks(data["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(OUT / "option_2.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    main()
