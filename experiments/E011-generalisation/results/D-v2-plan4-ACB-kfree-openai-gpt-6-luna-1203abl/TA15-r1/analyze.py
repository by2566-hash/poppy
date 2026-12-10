from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
con = duckdb.connect()
con.execute(f"""
    CREATE VIEW crashes AS
    SELECT crash_date, crash_time,
           number_of_pedestrians_injured AS ped_injured,
           number_of_pedestrians_killed AS ped_killed
    FROM read_parquet('{PARQUET.as_posix()}')
""")

group_expression = """
    CASE WHEN dayofweek(crash_date) IN (0, 6) THEN 'Weekend' ELSE 'Weekday' END
    || ' · ' ||
    CASE WHEN hour(crash_time) >= 22 OR hour(crash_time) < 5
         THEN 'late night' ELSE 'other hours' END
"""
groups = [
    "Weekday · other hours",
    "Weekday · late night",
    "Weekend · other hours",
    "Weekend · late night",
]
scope = "year(crash_date) BETWEEN 2013 AND 2025 AND crash_time IS NOT NULL AND ped_injured IS NOT NULL AND ped_killed IS NOT NULL"

# Framing 1: absolute recorded pedestrian casualties by time category.
values1 = con.execute(f"""
    SELECT {group_expression} AS time_category,
           sum(ped_injured) AS pedestrian_injuries,
           sum(ped_killed) AS pedestrian_deaths,
           sum(ped_injured + ped_killed) AS pedestrian_casualties
    FROM crashes
    WHERE {scope}
    GROUP BY time_category
""").df()
values1["time_category"] = pd.Categorical(values1["time_category"], categories=groups, ordered=True)
values1 = values1.sort_values("time_category").reset_index(drop=True)
values1["time_category"] = values1["time_category"].astype(str)
values1.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(9.2, 5.5))
colors = ["#9eabb5", "#9eabb5", "#9eabb5", "#c13e62"]
bars = ax.bar(values1["time_category"], values1["pedestrian_casualties"], color=colors, width=0.68)
ax.bar_label(bars, labels=[f"{int(v):,}" for v in values1["pedestrian_casualties"]], padding=4, fontsize=10)
ax.set_title("Pedestrian casualties in NYC police-reported crashes, 2013–2025", loc="left", fontsize=15, weight="bold", pad=16)
ax.text(0, 1.015, "Injuries + deaths by day and clock-hour group · Counts, not exposure-adjusted risk",
        transform=ax.transAxes, fontsize=10, color="#46525c", va="bottom")
ax.set_ylabel("Recorded pedestrian casualties")
ax.set_xlabel("")
ax.tick_params(axis="x", labelrotation=0)
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", color="#dce2e6", linewidth=0.7)
ax.set_axisbelow(True)
fig.text(0.01, 0.01, "Weekend = Saturday/Sunday; late night = 10:00 p.m.–4:59 a.m. by crash calendar date. No pedestrian exposure data.", fontsize=8.5, color="#46525c")
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

# Framing 2: pedestrian-casualty-involving crashes as a share of all crashes.
values2 = con.execute(f"""
    SELECT {group_expression} AS time_category,
           count(*) AS crash_rows,
           count(*) FILTER (WHERE ped_injured + ped_killed > 0) AS crashes_with_pedestrian_casualty
    FROM crashes
    WHERE {scope}
    GROUP BY time_category
""").df()
values2["share_percent"] = values2["crashes_with_pedestrian_casualty"] / values2["crash_rows"] * 100
values2["time_category"] = pd.Categorical(values2["time_category"], categories=groups, ordered=True)
values2 = values2.sort_values("time_category").reset_index(drop=True)
values2["time_category"] = values2["time_category"].astype(str)
values2.to_csv(OUT / "values_2.csv", index=False)

fig, ax = plt.subplots(figsize=(9.2, 5.5))
colors = ["#9eabb5", "#9eabb5", "#9eabb5", "#c13e62"]
bars = ax.bar(values2["time_category"], values2["share_percent"], color=colors, width=0.68)
ax.bar_label(bars, labels=[f"{v:.2f}%" for v in values2["share_percent"]], padding=4, fontsize=10)
ax.set_title("Share of NYC police-reported crashes involving pedestrian casualties, 2013–2025", loc="left", fontsize=14, weight="bold", pad=16)
ax.text(0, 1.015, "Pedestrian injury or death crashes ÷ all reported crash rows in each time group",
        transform=ax.transAxes, fontsize=10, color="#46525c", va="bottom")
ax.set_ylabel("Crash rows involving pedestrian casualty (%)")
ax.set_xlabel("")
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", color="#dce2e6", linewidth=0.7)
ax.set_axisbelow(True)
fig.text(0.01, 0.01, "Weekend = Saturday/Sunday; late night = 10:00 p.m.–4:59 a.m. by crash calendar date. Not risk per pedestrian exposure.", fontsize=8.5, color="#46525c")
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
