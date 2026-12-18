from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
YEARS = (2024, 2025)
BOROUGHS = "'MANHATTAN', 'BRONX', 'BROOKLYN', 'QUEENS', 'STATEN ISLAND'"
MONTHS = list(range(1, 13))
MONTH_LABELS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def base_grid():
    return pd.MultiIndex.from_product([YEARS, MONTHS], names=["year", "month"]).to_frame(index=False)


def chart(data, option_id, y_column, y_label, title, subtitle, percent=False):
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    colors = {2024: "#5470A8", 2025: "#D07836"}
    for year in YEARS:
        yearly = data[data["year"] == year].sort_values("month")
        ax.plot(
            yearly["month"], yearly[y_column], marker="o", linewidth=2.2,
            markersize=5, color=colors[year], label=str(year),
        )
    ax.set_xticks(MONTHS, MONTH_LABELS)
    ax.set_xlim(1, 12)
    ax.set_ylabel(y_label)
    ax.set_xlabel("Calendar month")
    if percent:
        ax.yaxis.set_major_formatter(lambda x, pos: f"{x:.1f}%")
    ax.grid(axis="y", color="#D9DEE7", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(title="Year", frameon=False, ncol=2, loc="best")
    fig.suptitle(title, fontsize=14, fontweight="bold", x=0.08, ha="left", y=0.98)
    ax.set_title(subtitle, loc="left", fontsize=9, color="#555555", pad=12)
    fig.tight_layout(rect=[0, 0.02, 1, 0.91])
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


con = duckdb.connect()
data_path = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, borough FROM read_parquet('{data_path}')")

monthly_manhattan = con.execute(
    """
    SELECT year(crash_date) AS year, month(crash_date) AS month, count(*) AS crashes
    FROM crashes
    WHERE year(crash_date) IN (2024, 2025)
      AND upper(trim(borough)) = 'MANHATTAN'
    GROUP BY year, month
    ORDER BY year, month
    """
).df()
values_1 = base_grid().merge(monthly_manhattan, how="left", on=["year", "month"])
values_1["crashes"] = values_1["crashes"].fillna(0).astype(int)
values_1.to_csv(OUT / "values_1.csv", index=False)
chart(
    values_1, 1, "crashes", "Police-reported crashes",
    "Monthly police-reported crash counts | Manhattan-coded crashes",
    "2024 vs 2025. Borough-level count proxy; not toll-zone crash risk per vehicle.",
)

monthly_share = con.execute(
    f"""
    SELECT year(crash_date) AS year, month(crash_date) AS month,
           count(*) FILTER (WHERE upper(trim(borough)) = 'MANHATTAN') AS manhattan_crashes,
           count(*) AS borough_assigned_crashes,
           100.0 * count(*) FILTER (WHERE upper(trim(borough)) = 'MANHATTAN') / count(*) AS manhattan_share_pct
    FROM crashes
    WHERE year(crash_date) IN (2024, 2025)
      AND upper(trim(borough)) IN ({BOROUGHS})
    GROUP BY year, month
    ORDER BY year, month
    """
).df()
values_2 = base_grid().merge(monthly_share, how="left", on=["year", "month"])
values_2[["manhattan_crashes", "borough_assigned_crashes"]] = values_2[
    ["manhattan_crashes", "borough_assigned_crashes"]
].fillna(0).astype(int)
values_2["manhattan_share_pct"] = values_2["manhattan_share_pct"].fillna(0.0)
values_2.to_csv(OUT / "values_2.csv", index=False)
chart(
    values_2, 2, "manhattan_share_pct", "Manhattan share of borough-assigned crashes",
    "Monthly Manhattan share of NYC borough-assigned crashes",
    "2024 vs 2025. Borough-level share proxy; not toll-zone crash risk per vehicle.",
    percent=True,
)

con.close()
