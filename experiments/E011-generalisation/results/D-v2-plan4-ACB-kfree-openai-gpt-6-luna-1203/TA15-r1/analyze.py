from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
PARQUET = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
YEARS = (2013, 2025)
GROUPS = [
    "Weekend late night",
    "Weekend other",
    "Weekday late night",
    "Weekday other",
]
LABELS = {
    "Weekend late night": "Weekend late night\n(Fri-Sun nights, 10 pm-3:59 am)",
    "Weekend other": "Weekend other\n(Sat-Sun, 4 am-9:59 pm)",
    "Weekday late night": "Weekday late night\n(Mon-Thu nights, 10 pm-3:59 am)",
    "Weekday other": "Weekday other\n(Mon-Fri, 4 am-9:59 pm)",
}

path = str(PARQUET).replace("'", "''")
con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{path}')")

# Assign 00:00-03:59 to the preceding night's weekday. Weekend late-night
# therefore includes Friday, Saturday, and Sunday nights through 03:59.
group_sql = """
CASE
  WHEN (hour(crash_time) >= 22 OR hour(crash_time) < 4)
       AND (CASE WHEN hour(crash_time) < 4
                 THEN (dayofweek(crash_date) + 6) % 7
                 ELSE dayofweek(crash_date) END) IN (0, 5, 6)
    THEN 'Weekend late night'
  WHEN dayofweek(crash_date) IN (0, 6)
       AND hour(crash_time) >= 4 AND hour(crash_time) < 22
    THEN 'Weekend other'
  WHEN (hour(crash_time) >= 22 OR hour(crash_time) < 4)
    THEN 'Weekday late night'
  ELSE 'Weekday other'
END
"""

query = f"""
SELECT {group_sql} AS period,
       count(*) AS eligible_crash_rows,
       sum(number_of_pedestrians_injured) AS pedestrian_injuries,
       sum(number_of_pedestrians_killed) AS pedestrian_deaths,
       sum(number_of_pedestrians_injured + number_of_pedestrians_killed) AS pedestrian_casualties,
       count(*) FILTER (WHERE number_of_pedestrians_injured > 0
                         OR number_of_pedestrians_killed > 0) AS ped_injury_or_death_crashes
FROM crashes
WHERE year(crash_date) BETWEEN {YEARS[0]} AND {YEARS[1]}
  AND crash_time IS NOT NULL
  AND number_of_pedestrians_injured IS NOT NULL
  AND number_of_pedestrians_killed IS NOT NULL
GROUP BY period
"""
data = con.execute(query).df().set_index("period").reindex(GROUPS).reset_index()
if data.isna().any().any():
    raise RuntimeError("Expected all four groups to contain rows and no missing outcome fields")
data["share_crashes_with_pedestrian_injury_or_death_pct"] = (
    100 * data["ped_injury_or_death_crashes"] / data["eligible_crash_rows"]
)

# Option 1: cumulative casualty burden (no denominator).
values_1 = data[[
    "period", "pedestrian_injuries", "pedestrian_deaths", "pedestrian_casualties"
]].copy()
values_1.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(11, 6.3))
positions = range(len(data))
injury_color = ["#176B87" if p == "Weekend late night" else "#5B9EAD" for p in data["period"]]
death_color = ["#D94841" if p == "Weekend late night" else "#E99A93" for p in data["period"]]
bars_i = ax.bar(positions, data["pedestrian_injuries"], color=injury_color, label="Pedestrians injured")
bars_d = ax.bar(
    positions, data["pedestrian_deaths"], bottom=data["pedestrian_injuries"],
    color=death_color, label="Pedestrians killed"
)
for i, total in enumerate(data["pedestrian_casualties"]):
    ax.text(i, total + max(data["pedestrian_casualties"]) * 0.012, f"{int(total):,}", ha="center", va="bottom", fontsize=10)
ax.set_xticks(list(positions), [LABELS[p] for p in data["period"]])
ax.set_ylabel("Recorded pedestrian casualties (people)")
ax.set_title("Recorded pedestrian casualties by time period\nNYC police-reported motor-vehicle crashes, 2013-2025")
ax.text(
    0.5, -0.22,
    "Aggregate counts, not risk per pedestrian or trip; periods differ in duration and pedestrian exposure is unavailable.",
    transform=ax.transAxes, ha="center", va="top", fontsize=9, color="#444444"
)
ax.legend(frameon=False, ncol=2, loc="upper left")
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", alpha=0.2)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

# Option 2: pedestrian injury/death crashes as a share of all eligible crashes.
values_2 = data[[
    "period", "ped_injury_or_death_crashes", "eligible_crash_rows",
    "share_crashes_with_pedestrian_injury_or_death_pct",
]].copy()
values_2.to_csv(OUT / "values_2.csv", index=False)

fig, ax = plt.subplots(figsize=(11, 6.3))
bars = ax.bar(
    list(positions), data["share_crashes_with_pedestrian_injury_or_death_pct"],
    color=["#176B87" if p == "Weekend late night" else "#8BB8C2" for p in data["period"]]
)
for bar, value in zip(bars, data["share_crashes_with_pedestrian_injury_or_death_pct"]):
    ax.text(bar.get_x() + bar.get_width() / 2, value + max(data["share_crashes_with_pedestrian_injury_or_death_pct"]) * 0.018,
            f"{value:.2f}%", ha="center", va="bottom", fontsize=10)
ax.set_xticks(list(positions), [LABELS[p] for p in data["period"]])
ax.set_ylabel("Crash rows with pedestrian injury or death (%)")
ax.set_title("Share of crashes involving pedestrian injury or death\nNYC police-reported motor-vehicle crashes, 2013-2025")
ax.text(
    0.5, -0.22,
    "Denominator is crash rows, not pedestrian exposure; this is not per-person or per-trip risk.",
    transform=ax.transAxes, ha="center", va="top", fontsize=9, color="#444444"
)
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", alpha=0.2)
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print(data.to_string(index=False))
