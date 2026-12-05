from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


DATA = "data/crashes.parquet"
OUT = Path("out")
YEARS = list(range(2013, 2026))
BOROUGHS = ["BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND"]
UNKNOWN = "Borough not recorded / other"


def load_planned_population():
    con = duckdb.connect()
    df = con.execute(
        f"""
        SELECT CAST(crash_date AS DATE) AS crash_date, borough
        FROM read_parquet('{DATA}')
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
        """
    ).fetchdf()
    df["year"] = pd.to_datetime(df["crash_date"]).dt.year
    normalized = df["borough"].astype("string").str.strip().str.upper()
    df["borough_group"] = normalized.where(normalized.isin(BOROUGHS), UNKNOWN)
    return df


def main():
    df = load_planned_population()
    category_order = BOROUGHS + [UNKNOWN]

    # Framing 1: period crash-row counts, with borough-less rows visible.
    counts = (
        df.groupby("borough_group", dropna=False)
        .size()
        .reindex(category_order, fill_value=0)
        .rename("crash_count")
        .rename_axis("borough")
        .reset_index()
    )
    counts.to_csv(OUT / "values_1.csv", index=False)
    ordered = counts.sort_values("crash_count", ascending=True)
    fig, ax = plt.subplots(figsize=(10, 5.8))
    colors = ["#8b99a8" if name == UNKNOWN else "#2878B5" for name in ordered["borough"]]
    bars = ax.barh(ordered["borough"], ordered["crash_count"], color=colors)
    ax.bar_label(bars, labels=[f"{v:,.0f}" for v in ordered["crash_count"]], padding=5, fontsize=9)
    ax.set_xlabel("Police-reported crash rows (count)")
    ax.set_ylabel("Recorded borough")
    ax.set_title("Crash count by recorded borough | NYC crash records, 2013–2025", loc="left", weight="bold")
    fig.text(
        0.01, 0.01,
        "Counts are not per-resident rates. Borough is unrecorded for 30.9% of period rows; resident-population denominators are unavailable.",
        ha="left", fontsize=9, color="#444444",
    )
    ax.grid(axis="x", alpha=0.22)
    ax.set_axisbelow(True)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # Framing 2: annual crash-row counts, grouped by year and recorded borough.
    annual = (
        df.groupby(["year", "borough_group"], dropna=False)
        .size()
        .rename("crash_count")
        .reset_index()
        .rename(columns={"borough_group": "borough"})
    )
    full_index = pd.MultiIndex.from_product([YEARS, category_order], names=["year", "borough"])
    annual = (
        annual.set_index(["year", "borough"])
        .reindex(full_index, fill_value=0)
        .reset_index()
    )
    annual["annual_crash_count"] = annual.groupby("year")["crash_count"].transform("sum")
    annual["share_percent"] = 100 * annual["crash_count"] / annual["annual_crash_count"]
    annual.to_csv(OUT / "values_2.csv", index=False)
    palette = {
        "BRONX": "#E69F00",
        "BROOKLYN": "#0072B2",
        "MANHATTAN": "#009E73",
        "QUEENS": "#CC79A7",
        "STATEN ISLAND": "#D55E00",
        UNKNOWN: "#555555",
    }
    fig, ax = plt.subplots(figsize=(11, 6.2))
    for borough in category_order:
        series = annual[annual["borough"] == borough]
        ax.plot(
            series["year"], series["share_percent"],
            marker="o", markersize=3.5, linewidth=2 if borough != UNKNOWN else 1.8,
            linestyle="--" if borough == UNKNOWN else "-",
            color=palette[borough], label=borough,
        )
    ax.set_xticks(YEARS)
    ax.tick_params(axis="x", rotation=45)
    ax.set_ylabel("Share of all police-reported crash rows in year (%)")
    ax.set_xlabel("Calendar year")
    ax.set_title("Annual share of NYC police-reported crash records by recorded borough | 2013–2025", loc="left", weight="bold")
    ax.legend(title="Recorded borough", frameon=False, ncol=2)
    ax.grid(alpha=0.22)
    ax.set_axisbelow(True)
    fig.text(
        0.01, 0.01,
        "Share = group's crash rows / all crash rows in that year. This is not a per-resident rate; borough is unrecorded for 30.9% of period rows and resident denominators are unavailable.",
        ha="left", fontsize=9, color="#444444",
    )
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
