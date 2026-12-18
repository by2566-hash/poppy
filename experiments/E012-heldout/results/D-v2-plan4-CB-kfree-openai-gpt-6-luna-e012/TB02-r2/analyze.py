from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent
FACTOR_COLS = [f"contributing_factor_vehicle_{n}" for n in range(1, 6)]
YEARS = list(range(2013, 2026))


def main():
    factor_match = " OR ".join(f'"{c}" = \'Aggressive Driving/Road Rage\'' for c in FACTOR_COLS)
    escaped_data = str(DATA).replace("'", "''")
    con = duckdb.connect()
    query = f"""
        SELECT
            year(crash_date) AS year,
            count(*) AS crash_rows,
            count(*) FILTER (WHERE {factor_match}) AS tagged_crash_rows
        FROM read_parquet('{escaped_data}')
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
        GROUP BY year
        ORDER BY year
    """
    df = con.execute(query).fetchdf()
    if df["year"].tolist() != YEARS:
        raise ValueError(f"Expected full years {YEARS}, got {df['year'].tolist()}")
    df["tagged_share_percent"] = 100 * df["tagged_crash_rows"] / df["crash_rows"]
    df.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")
    df.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

    # Absolute annual count framing.
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    ax.plot(df["year"], df["tagged_crash_rows"], color="#b23a48", linewidth=2.8, marker="o", markersize=5.5)
    ax.set_title("NYC crashes tagged ‘Aggressive Driving/Road Rage’ — annual count, 2013–2025", loc="left", fontsize=14, weight="bold", pad=37)
    ax.text(0, 1.025, "Police-reported factor label proxy; not all road rage. Partial 2012 and 2026 excluded.", transform=ax.transAxes, fontsize=9.5, color="#555555", va="bottom")
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Tagged crash rows")
    ax.set_xticks(YEARS)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", color="#dddddd", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_ylim(bottom=0)
    fig.tight_layout()
    fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # Share-of-crashes framing.
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    ax.plot(df["year"], df["tagged_share_percent"], color="#2364aa", linewidth=2.8, marker="o", markersize=5.5)
    ax.set_title("Share of NYC crashes tagged ‘Aggressive Driving/Road Rage’, 2013–2025", loc="left", fontsize=14, weight="bold", pad=37)
    ax.text(0, 1.025, "Tagged crash rows ÷ all crash rows; police-reported proxy. Partial 2012 and 2026 excluded.", transform=ax.transAxes, fontsize=9.5, color="#555555", va="bottom")
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Tagged crashes (% of all crashes)")
    ax.set_xticks(YEARS)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", color="#dddddd", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_ylim(bottom=0)
    fig.tight_layout()
    fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    print(df.to_string(index=False, formatters={"tagged_share_percent": "{:.3f}".format}))


if __name__ == "__main__":
    main()
