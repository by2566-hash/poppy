from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
DATA = str(ROOT / "data" / "crashes.parquet").replace("'", "''")
YEARS = list(range(2013, 2026))
KNOWN = ["BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND"]
UNKNOWN_GROUP = "Borough not reported/unrecognized"


def get_rows():
    con = duckdb.connect()
    rows = con.execute(
        f"""
        SELECT CAST(crash_date AS DATE) AS crash_date, borough
        FROM read_parquet('{DATA}')
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
        """
    ).df()
    rows["year"] = pd.to_datetime(rows["crash_date"]).dt.year
    normalized = rows["borough"].astype("string").str.strip().str.upper()
    rows["borough_group"] = normalized.where(normalized.isin(KNOWN), UNKNOWN_GROUP)
    rows["borough_group"] = rows["borough_group"].astype(str)
    return rows


def make_total_counts(rows):
    values = (
        rows.groupby("borough_group", as_index=False)
        .size()
        .rename(columns={"size": "crash_records"})
        .sort_values("crash_records", ascending=False)
    )
    values.to_csv(OUT / "values_1.csv", index=False)

    fig, ax = plt.subplots(figsize=(10, 5.8))
    plot_values = values.sort_values("crash_records", ascending=True)
    colors = ["#b8c2cc" if group == UNKNOWN_GROUP else "#2878B5" for group in plot_values["borough_group"]]
    bars = ax.barh(plot_values["borough_group"], plot_values["crash_records"], color=colors)
    ax.bar_label(bars, labels=[f"{int(v):,}" for v in plot_values["crash_records"]], padding=4, fontsize=9)
    ax.set_xlabel("Police-reported crash records (count)")
    ax.set_ylabel("")
    ax.set_title("NYC police-reported crash-record counts by borough\nCrashes dated 2013–2025")
    ax.text(
        0,
        -0.17,
        "Not a per-resident rate. Borough-not-reported records remain a separate group.",
        transform=ax.transAxes,
        fontsize=9,
        color="#444444",
    )
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="x", alpha=0.22)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def make_annual_shares(rows):
    annual = (
        rows.groupby(["year", "borough_group"], as_index=False)
        .size()
        .rename(columns={"size": "crash_records"})
    )
    totals = rows.groupby("year").size().rename("annual_total_records")
    annual = annual.merge(totals, on="year", how="left")
    full = pd.MultiIndex.from_product([YEARS, KNOWN + [UNKNOWN_GROUP]], names=["year", "borough_group"])
    annual = (
        annual.set_index(["year", "borough_group"])
        .reindex(full, fill_value=0)
        .reset_index()
    )
    annual["annual_total_records"] = annual["year"].map(totals)
    annual["annual_share_pct"] = annual["crash_records"] / annual["annual_total_records"] * 100
    annual = annual[["year", "borough_group", "crash_records", "annual_total_records", "annual_share_pct"]]
    annual.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

    fig, ax = plt.subplots(figsize=(11, 6.5))
    colors = {
        "BRONX": "#D1495B",
        "BROOKLYN": "#2878B5",
        "MANHATTAN": "#ED9B40",
        "QUEENS": "#4C956C",
        "STATEN ISLAND": "#79589F",
        UNKNOWN_GROUP: "#777777",
    }
    labels = {
        "BRONX": "Bronx",
        "BROOKLYN": "Brooklyn",
        "MANHATTAN": "Manhattan",
        "QUEENS": "Queens",
        "STATEN ISLAND": "Staten Island",
        UNKNOWN_GROUP: UNKNOWN_GROUP,
    }
    for group in KNOWN + [UNKNOWN_GROUP]:
        series = annual[annual["borough_group"] == group]
        ax.plot(
            series["year"],
            series["annual_share_pct"],
            marker="o",
            linewidth=2,
            markersize=4,
            label=labels[group],
            color=colors[group],
        )
    ax.set_xticks(YEARS)
    ax.set_xticklabels(YEARS, rotation=45)
    ax.set_ylabel("Share of all crash records in that year (%)")
    ax.set_xlabel("Calendar year")
    ax.set_title("Annual share of NYC police-reported crash records by borough\nCrashes dated 2013–2025; all records form each year's denominator")
    ax.text(
        0,
        -0.22,
        "Record-composition shares, not per-resident rates; missing boroughs are retained as a separate group.",
        transform=ax.transAxes,
        fontsize=9,
        color="#444444",
    )
    ax.legend(ncol=2, frameon=False, loc="upper left")
    ax.grid(axis="y", alpha=0.22)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    rows = get_rows()
    make_total_counts(rows)
    make_annual_shares(rows)
    print("Option 1 counts:")
    print(pd.read_csv(OUT / "values_1.csv").to_string(index=False))
    print("Option 2 borough shares by year:")
    shares = pd.read_csv(OUT / "values_2.csv")
    print(shares[shares["borough_group"].isin(KNOWN)].pivot(index="year", columns="borough_group", values="annual_share_pct").round(2).to_string())


if __name__ == "__main__":
    main()
