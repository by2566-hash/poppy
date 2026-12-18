from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
PARQUET = (ROOT / "data" / "crashes.parquet").as_posix()
FACTOR_COLUMNS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]


def annual_crash_rows(db):
    return db.execute(
        f"""SELECT year(crash_date) AS year, count(*) AS crash_rows
            FROM read_parquet('{PARQUET}')
            WHERE crash_date >= DATE '2013-01-01'
              AND crash_date < DATE '2026-01-01'
            GROUP BY year(crash_date)
            ORDER BY year"""
    ).df()


def annual_pavement_slippery_share(db):
    cols = ", ".join(FACTOR_COLUMNS)
    target = " OR ".join(
        f"lower(trim(coalesce({column}, ''))) = 'pavement slippery'"
        for column in FACTOR_COLUMNS
    )
    return db.execute(
        f"""SELECT year(crash_date) AS year,
                   count(*) AS all_crash_rows,
                   count(*) FILTER (WHERE {target}) AS pavement_slippery_crash_rows
            FROM (
                SELECT crash_date, {cols}
                FROM read_parquet('{PARQUET}')
                WHERE crash_date >= DATE '2013-01-01'
                  AND crash_date < DATE '2026-01-01'
            ) AS in_period
            GROUP BY year(crash_date)
            ORDER BY year"""
    ).df()


def save_count_chart(data):
    data.to_csv(OUT / "values_1.csv", index=False)
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.bar(data["year"], data["crash_rows"], color="#35688c", width=0.78)
    ax.set_title(
        "Annual number of police-reported motor vehicle crashes in NYC, 2013–2025",
        loc="left",
        fontsize=14,
        pad=18,
    )
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Crash rows")
    ax.set_xticks(data["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    fig.text(
        0.01,
        0.01,
        "Limitation: crash volume is not weather-specific; the file has no rain/dry classification or exposure measure.",
        fontsize=9,
    )
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def save_share_chart(data):
    data["share_pct"] = 100 * data["pavement_slippery_crash_rows"] / data["all_crash_rows"]
    data.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.plot(data["year"], data["share_pct"], marker="o", linewidth=2, color="#b56536")
    ax.set_title(
        "Share of police-reported NYC crashes tagged ‘Pavement Slippery’, 2013–2025",
        loc="left",
        fontsize=14,
        pad=18,
    )
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Share of all crash rows (%)")
    ax.set_xticks(data["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.grid(alpha=0.25)
    fig.text(
        0.01,
        0.01,
        "Limited proxy only: this factor is not rainfall; no rainy/dry comparison or travel-exposure denominator is available.",
        fontsize=9,
    )
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    db = duckdb.connect()
    counts = annual_crash_rows(db)
    shares = annual_pavement_slippery_share(db)
    db.close()
    save_count_chart(counts)
    save_share_chart(shares)


if __name__ == "__main__":
    main()
