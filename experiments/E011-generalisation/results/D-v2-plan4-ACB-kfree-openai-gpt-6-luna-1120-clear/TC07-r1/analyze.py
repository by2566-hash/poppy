from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "crashes.parquet"
data_path = str(DATA).replace("'", "''")
con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, borough, number_of_pedestrians_injured FROM read_parquet('{data_path}')")

borough_group = """
CASE
  WHEN borough IS NULL OR TRIM(borough) = '' THEN 'Unknown'
  WHEN UPPER(TRIM(borough)) = 'BRONX' THEN 'Bronx'
  WHEN UPPER(TRIM(borough)) = 'BROOKLYN' THEN 'Brooklyn'
  WHEN UPPER(TRIM(borough)) = 'MANHATTAN' THEN 'Manhattan'
  WHEN UPPER(TRIM(borough)) = 'QUEENS' THEN 'Queens'
  WHEN UPPER(TRIM(borough)) = 'STATEN ISLAND' THEN 'Staten Island'
  ELSE TRIM(borough)
END
"""
borough_order = {
    "Bronx": 0,
    "Brooklyn": 1,
    "Manhattan": 2,
    "Queens": 3,
    "Staten Island": 4,
    "Unknown": 5,
}


def load_values(grouping):
    if grouping == "borough":
        group_select = f"{borough_group} AS borough"
        group_by = "borough"
        order_by = "borough"
    else:
        group_select = f"EXTRACT(YEAR FROM crash_date)::INTEGER AS year, {borough_group} AS borough"
        group_by = "year, borough"
        order_by = "year, borough"
    query = f"""
        SELECT {group_select},
               COUNT(*) FILTER (WHERE number_of_pedestrians_injured >= 1)::BIGINT AS pedestrian_injury_crashes,
               COUNT(*)::BIGINT AS all_crashes,
               100.0 * COUNT(*) FILTER (WHERE number_of_pedestrians_injured >= 1) / COUNT(*) AS percentage
        FROM crashes
        WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
        GROUP BY {group_by}
        ORDER BY {order_by}
    """
    df = con.execute(query).df()
    df["borough_order"] = df["borough"].map(borough_order).fillna(99).astype(int)
    if "year" in df.columns:
        df = df.sort_values(["year", "borough_order"]).drop(columns="borough_order")
        return df[["year", "borough", "pedestrian_injury_crashes", "all_crashes", "percentage"]]
    df = df.sort_values("borough_order").drop(columns="borough_order")
    return df[["borough", "pedestrian_injury_crashes", "all_crashes", "percentage"]]


pooled = load_values("borough")
pooled.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")

plt.rcParams.update({"font.size": 10, "axes.titlesize": 14, "axes.labelsize": 11})
fig, ax = plt.subplots(figsize=(9, 5.2))
bars = ax.barh(pooled["borough"], pooled["percentage"], color="#3377A8")
ax.invert_yaxis()
ax.set_xlabel("Crashes with ≥1 pedestrian injured (% of all crashes in group)")
ax.set_title("Crashes with ≥1 pedestrian injured by borough, 2013–2025", loc="left", pad=28)
ax.text(0, 1.015, "Pooled share of all NYC police-reported crashes; NULL/blank borough is grouped as Unknown",
        transform=ax.transAxes, ha="left", va="bottom", fontsize=9, color="#444444")
ax.set_xlim(0, max(pooled["percentage"]) * 1.18)
ax.grid(axis="x", alpha=0.22)
ax.set_axisbelow(True)
for bar, value in zip(bars, pooled["percentage"]):
    ax.text(value + max(pooled["percentage"]) * 0.012, bar.get_y() + bar.get_height() / 2,
            f"{value:.2f}%", va="center", fontsize=9)
fig.text(0.01, 0.015, "Limitation: 659,713 crashes (30.9%) have missing/blank borough and appear as Unknown.",
         ha="left", fontsize=8.5, color="#444444")
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

annual = load_values("year_borough")
annual.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

fig, ax = plt.subplots(figsize=(10, 6.2))
colors = {
    "Bronx": "#276FBF",
    "Brooklyn": "#D1495B",
    "Manhattan": "#2A9D8F",
    "Queens": "#E09F3E",
    "Staten Island": "#7353BA",
    "Unknown": "#555555",
}
for borough in ["Bronx", "Brooklyn", "Manhattan", "Queens", "Staten Island", "Unknown"]:
    group = annual[annual["borough"] == borough]
    ax.plot(group["year"], group["percentage"], marker="o", linewidth=1.8, markersize=4,
            color=colors[borough], label=borough,
            linestyle="--" if borough == "Unknown" else "-")
ax.set_xticks(range(2013, 2026, 1))
ax.set_xlim(2013, 2025)
ax.set_ylabel("Crashes with ≥1 pedestrian injured (% of all crashes in group/year)")
ax.set_xlabel("Crash year")
ax.set_title("Annual share of NYC police-reported crashes with ≥1 pedestrian injured", loc="left", pad=28)
ax.text(0, 1.015, "Each point uses all crash rows in that borough and year; NULL/blank borough is Unknown",
        transform=ax.transAxes, ha="left", va="bottom", fontsize=9, color="#444444")
ax.grid(alpha=0.22)
ax.legend(title="Borough group", ncol=3, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.16))
fig.text(0.01, 0.015,
         "Limitation: 659,713 crashes (30.9%) have missing/blank borough and appear as Unknown; annual crash-row denominators change.",
         ha="left", fontsize=8.5, color="#444444")
fig.tight_layout(rect=(0.18, 0.10, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

con.close()
