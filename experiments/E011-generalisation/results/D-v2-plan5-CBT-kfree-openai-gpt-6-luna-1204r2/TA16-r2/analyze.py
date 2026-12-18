from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]


def main():
    con = duckdb.connect()
    factor_matches = " OR ".join(
        f"contains(lower(coalesce({col}, '')), 'alcohol')" for col in FACTORS
    )
    path = str(DATA).replace("'", "''")
    data = con.execute(
        f"""
        SELECT year(crash_date) AS year,
               count(*) AS all_crash_rows,
               count(*) FILTER (WHERE {factor_matches}) AS recorded_alcohol_crash_rows
        FROM read_parquet('{path}')
        WHERE crash_date >= DATE '2017-01-01'
          AND crash_date < DATE '2026-01-01'
        GROUP BY year
        ORDER BY year
        """
    ).fetchdf()
    data["recorded_alcohol_share_percent"] = (
        data["recorded_alcohol_crash_rows"] / data["all_crash_rows"] * 100
    )
    data.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")
    data.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

    plt.rcParams.update({"font.size": 10, "axes.titlesize": 14})

    fig, ax = plt.subplots(figsize=(9.5, 5.4))
    ax.plot(data["year"], data["recorded_alcohol_crash_rows"], marker="o", linewidth=2.2, color="#176B87")
    ax.set_title("Annual count of NYC crash reports with recorded alcohol involvement\nComplete calendar years 2017–2025")
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Crash reports with an alcohol-related factor")
    ax.set_xticks(data["year"])
    ax.grid(axis="y", alpha=0.25)
    fig.text(
        0.01, 0.01,
        "Recorded when any of five contributing-factor fields contains 'alcohol'; missing/Unspecified does not qualify. "
        "Factor fields are frequently incomplete; factor 1 missing/Unspecified rises from 21.8% (2017) to 26.4% (2025).",
        ha="left", va="bottom", fontsize=8, wrap=True,
    )
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9.5, 5.4))
    ax.plot(data["year"], data["recorded_alcohol_share_percent"], marker="o", linewidth=2.2, color="#A44A3F")
    ax.set_title("Share of NYC crash reports with recorded alcohol involvement\nComplete calendar years 2017–2025")
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Crash reports with an alcohol-related factor (%)")
    ax.set_xticks(data["year"])
    ax.grid(axis="y", alpha=0.25)
    fig.text(
        0.01, 0.01,
        "Denominator is all crash reports, not traffic exposure; numerator requires an explicit alcohol factor. "
        "Factor fields are frequently incomplete; factor 1 missing/Unspecified rises from 21.8% (2017) to 26.4% (2025).",
        ha="left", va="bottom", fontsize=8, wrap=True,
    )
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
