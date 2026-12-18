from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent


def main():
    con = duckdb.connect()
    con.execute(
        f"""CREATE VIEW period_crashes AS
            SELECT YEAR(crash_date) AS year,
                   CASE UPPER(TRIM(borough))
                       WHEN 'BRONX' THEN 'Bronx'
                       WHEN 'BROOKLYN' THEN 'Brooklyn'
                       WHEN 'MANHATTAN' THEN 'Manhattan'
                       WHEN 'QUEENS' THEN 'Queens'
                       WHEN 'STATEN ISLAND' THEN 'Staten Island'
                       ELSE 'Unassigned/other'
                   END AS borough
            FROM read_parquet('{DATA}')
            WHERE crash_date >= DATE '2013-01-01'
              AND crash_date < DATE '2026-01-01'"""
    )

    total = con.execute(
        "SELECT borough, COUNT(*) AS crash_records FROM period_crashes GROUP BY borough"
    ).df()
    borough_order = ["Bronx", "Brooklyn", "Manhattan", "Queens", "Staten Island", "Unassigned/other"]
    total["borough"] = pd.Categorical(total["borough"], categories=borough_order, ordered=True)
    total = total.sort_values("borough").reset_index(drop=True)
    total["borough"] = total["borough"].astype(str)
    total.to_csv(OUT / "values_1.csv", index=False)

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(total["borough"], total["crash_records"], color=["#3b78a1"] * 5 + ["#969696"])
    ax.bar_label(bars, labels=[f"{v:,.0f}" for v in total["crash_records"]], padding=3, fontsize=9)
    ax.set_title("Police-reported crash rows by recorded borough, 2013–2025", loc="left", fontsize=14, weight="bold", pad=30)
    ax.text(0, 1.005, "One row per crash; cumulative counts are not rates per resident. 30.9% have no borough.",
            transform=ax.transAxes, fontsize=9, color="#444444")
    ax.set_ylabel("Crash records")
    ax.set_xlabel("Borough recorded in crash file")
    ax.tick_params(axis="x", rotation=20)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    yearly = con.execute(
        """WITH group_counts AS (
               SELECT year, borough, COUNT(*) AS crash_records
               FROM period_crashes GROUP BY year, borough
           ), totals AS (
               SELECT year, SUM(crash_records) AS total_crash_records
               FROM group_counts GROUP BY year
           )
           SELECT g.year, g.borough, g.crash_records, t.total_crash_records,
                  100.0 * g.crash_records / t.total_crash_records AS share_percent
           FROM group_counts g JOIN totals t USING (year)
           ORDER BY g.year, g.borough"""
    ).df()
    yearly.to_csv(OUT / "values_2.csv", index=False)

    shares = yearly.pivot(index="year", columns="borough", values="share_percent").fillna(0)
    shares = shares.reindex(columns=borough_order)
    colors = ["#3b78a1", "#1e638f", "#6e9bb6", "#5a826f", "#8fac69", "#969696"]
    fig, ax = plt.subplots(figsize=(12, 6.5))
    shares.plot(kind="bar", stacked=True, ax=ax, width=0.84, color=colors)
    ax.set_ylim(0, 100)
    ax.set_title("Annual share of NYC police-reported crash rows by recorded borough, 2013–2025",
                 loc="left", fontsize=14, weight="bold", pad=30)
    ax.text(0, 1.005, "Each year's denominator is all crash records that year, not residents; 30.9% across the period have no borough.",
            transform=ax.transAxes, fontsize=9, color="#444444")
    ax.set_ylabel("Share of that year's crash records (%)")
    ax.set_xlabel("Crash year")
    ax.set_xticklabels([str(year) for year in shares.index], rotation=0)
    ax.legend(title="Borough", bbox_to_anchor=(1.02, 1), loc="upper left", frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
