from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]


def main():
    con = duckdb.connect()
    path = str(DATA).replace("'", "''")
    any_alcohol = " OR ".join(
        f"UPPER(TRIM(COALESCE({col}, ''))) = 'ALCOHOL INVOLVEMENT'" for col in FACTORS
    )
    query = f"""
        SELECT YEAR(crash_date) AS year,
               COUNT(*) AS total_crashes,
               COUNT(*) FILTER (WHERE {any_alcohol}) AS alcohol_labeled_crashes
        FROM read_parquet('{path}')
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
        GROUP BY YEAR(crash_date)
        ORDER BY year
    """
    df = con.execute(query).df()
    df["alcohol_share_pct"] = df["alcohol_labeled_crashes"] / df["total_crashes"] * 100
    df.to_csv(OUT / "values_1.csv", index=False)
    df.to_csv(OUT / "values_2.csv", index=False)

    fig, ax = plt.subplots(figsize=(10, 5.8))
    ax.plot(df["year"], df["alcohol_labeled_crashes"], marker="o", linewidth=2, color="#176b87")
    ax.set_title("Annual count of crashes with a recorded alcohol factor\nNYC police-reported crashes, complete years 2013–2025", loc="left", fontsize=14, weight="bold")
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Crash rows with alcohol recorded")
    ax.set_xticks(df["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    fig.text(0.01, 0.01, "Limitation: a contributing-factor label is not proof of causation; missing/unspecified factors may conceal involvement. Partial 2012 and 2026 excluded.", fontsize=8.5)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 5.8))
    ax.plot(df["year"], df["alcohol_share_pct"], marker="o", linewidth=2, color="#a14b32")
    ax.set_title("Share of crashes with a recorded alcohol factor\nNYC police-reported crashes, complete years 2013–2025", loc="left", fontsize=14, weight="bold")
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Alcohol-labeled crash rows (% of all crash rows)")
    ax.set_xticks(df["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    fig.text(0.01, 0.01, "Limitation: a contributing-factor label is not proof of causation; missing/unspecified factors may conceal involvement. Denominator volume shifts sharply (2019–2020).", fontsize=8.5)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
