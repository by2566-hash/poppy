"""Build annual trend options from the final plans and save their plotted data."""
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
DATA = str(ROOT / "data" / "crashes.parquet")
OUT = Path(__file__).resolve().parent
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]


def main():
    match = " OR ".join(
        f"regexp_matches(upper(coalesce(\"{column}\", '')), 'MOTORCYCLE|MOTORBIKE')"
        for column in VEHICLE_COLUMNS
    )
    query = f"""
        SELECT year(crash_date) AS year,
               count(*) AS all_crash_records,
               count(*) FILTER (WHERE {match}) AS motorcycle_crash_records
        FROM read_parquet('{DATA}')
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
        GROUP BY year
        ORDER BY year
    """
    data = duckdb.sql(query).df()
    data["share_percent"] = data["motorcycle_crash_records"] / data["all_crash_records"] * 100

    # Option 1: annual absolute number of reported motorcycle/motorbike-coded crashes.
    values1 = data[["year", "motorcycle_crash_records"]]
    values1.to_csv(OUT / "values_1.csv", index=False)
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    ax.plot(values1["year"], values1["motorcycle_crash_records"], color="#125b8e", linewidth=2.4, marker="o", markersize=4.5)
    ax.set_title(
        "Annual count of police-reported NYC crash records\nwith explicit motorcycle/motorbike labels, 2013–2025",
        loc="left", fontsize=14, weight="bold", pad=14,
    )
    ax.set_xlabel("Crash year (complete calendar years, 2013–2025)")
    ax.set_ylabel("Crash records")
    ax.set_ylim(0, 2500)
    ax.set_xticks(values1["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", color="#d9e0e5", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(
        0.12, 0.015,
        "Counts include only records with MOTORCYCLE or MOTORBIKE in a vehicle-type field; unknown/other labels may hide crashes.",
        ha="left", fontsize=8.5, color="#444444",
    )
    fig.tight_layout(rect=(0, 0.055, 1, 1))
    fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # Option 2: share of all reported crash records in each complete calendar year.
    values2 = data[["year", "motorcycle_crash_records", "all_crash_records", "share_percent"]]
    values2.to_csv(OUT / "values_2.csv", index=False)
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    ax.plot(values2["year"], values2["share_percent"], color="#a34b20", linewidth=2.4, marker="o", markersize=4.5)
    ax.set_title(
        "Annual share of all police-reported NYC crash records\nwith explicit motorcycle/motorbike labels, 2013–2025",
        loc="left", fontsize=14, weight="bold", pad=14,
    )
    ax.set_xlabel("Crash year (complete calendar years, 2013–2025)")
    ax.set_ylabel("Share of all crash records (%)")
    ax.set_ylim(0, 2.7)
    ax.set_xticks(values2["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", color="#d9e0e5", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(
        0.12, 0.015,
        "Denominator: all reported crash records. Unknown/other vehicle labels remain in the denominator; this is not an exposure-adjusted risk rate.",
        ha="left", fontsize=8.5, color="#444444",
    )
    fig.tight_layout(rect=(0, 0.055, 1, 1))
    fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
