from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
YEAR_START = 2013
YEAR_END = 2025


def main() -> None:
    data_path = str(DATA).replace("'", "''")
    con = duckdb.connect()
    values = con.execute(
        f"""
        SELECT
          year(crash_date)::INTEGER AS year,
          count(*)::BIGINT AS all_crashes,
          count(*) FILTER (
            WHERE 'Alcohol Involvement' IN (
              contributing_factor_vehicle_1,
              contributing_factor_vehicle_2,
              contributing_factor_vehicle_3,
              contributing_factor_vehicle_4,
              contributing_factor_vehicle_5
            )
          )::BIGINT AS alcohol_recorded_crashes
        FROM read_parquet('{data_path}')
        WHERE year(crash_date) BETWEEN {YEAR_START} AND {YEAR_END}
        GROUP BY year(crash_date)
        ORDER BY year(crash_date)
        """
    ).df()
    con.close()

    values["alcohol_recorded_share_percent"] = (
        values["alcohol_recorded_crashes"] / values["all_crashes"] * 100
    )
    values.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")
    values.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

    plt.style.use("seaborn-v0_8-whitegrid")
    fig, ax = plt.subplots(figsize=(10, 5.8))
    ax.plot(
        values["year"],
        values["alcohol_recorded_crashes"],
        marker="o",
        linewidth=2.4,
        color="#a43a3a",
    )
    ax.set_title(
        "Annual count of NYC crashes with recorded alcohol involvement\n"
        "All police-reported crash rows, complete years 2013–2025",
        loc="left",
        fontsize=14,
        weight="bold",
    )
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Crash rows with recorded alcohol involvement")
    ax.set_xticks(values["year"])
    ax.tick_params(axis="x", rotation=45)
    fig.text(
        0.01,
        0.01,
        "Alcohol involvement = exact label in any of five contributing-factor fields; "
        "unknown/unrecorded involvement is not captured. Partial 2012 and 2026 excluded.",
        ha="left",
        fontsize=8.5,
    )
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 5.8))
    ax.plot(
        values["year"],
        values["alcohol_recorded_share_percent"],
        marker="o",
        linewidth=2.4,
        color="#31688e",
    )
    ax.set_title(
        "Share of NYC crashes with recorded alcohol involvement\n"
        "All police-reported crash rows as denominator, complete years 2013–2025",
        loc="left",
        fontsize=14,
        weight="bold",
    )
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Share of all crash rows (%)")
    ax.set_xticks(values["year"])
    ax.tick_params(axis="x", rotation=45)
    fig.text(
        0.01,
        0.01,
        "Alcohol involvement = exact label in any of five contributing-factor fields; "
        "unknown/unrecorded involvement is not captured. Partial 2012 and 2026 excluded.",
        ha="left",
        fontsize=8.5,
    )
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
