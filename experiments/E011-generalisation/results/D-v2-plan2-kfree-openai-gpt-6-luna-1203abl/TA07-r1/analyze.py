from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


OUT = Path("./out")
QUERY = """
WITH rush_hour AS (
    SELECT
        year(crash_date) AS year,
        number_of_persons_injured AS injured,
        number_of_persons_killed AS killed
    FROM read_parquet('./data/crashes.parquet')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2025-01-01'
      AND dayofweek(crash_date) BETWEEN 1 AND 5
      AND ((crash_time >= TIME '07:00:00' AND crash_time < TIME '10:00:00')
        OR (crash_time >= TIME '16:00:00' AND crash_time < TIME '19:00:00'))
      AND number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
)
SELECT
    year,
    sum(injured) AS people_injured,
    sum(killed) AS people_killed,
    sum(injured + killed) AS casualties,
    count(*) AS evaluable_crashes,
    count(*) FILTER (WHERE injured > 0 OR killed > 0) AS crashes_with_casualty
FROM rush_hour
GROUP BY year
ORDER BY year
"""

data = duckdb.sql(QUERY).df()
data.to_csv(OUT / "values_1.csv", index=False)
data[["year", "crashes_with_casualty", "evaluable_crashes"]].assign(
    percent_with_casualty=100 * data["crashes_with_casualty"] / data["evaluable_crashes"]
).to_csv(OUT / "values_2.csv", index=False)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titleweight": "bold",
})

fig, ax = plt.subplots(figsize=(10.5, 6.3))
ax.plot(data["year"], data["casualties"], color="#b42318", linewidth=2.8, marker="o", markersize=5)
ax.set_title("Recorded casualties in NYC weekday rush-hour crashes", loc="left", fontsize=16, pad=31)
ax.text(0, 1.02, "People injured + killed per year · 07:00–09:59 and 16:00–18:59 · Monday–Friday · 2013–2024",
        transform=ax.transAxes, fontsize=10.5, color="#444444", va="bottom")
ax.set_ylabel("People recorded injured or killed")
ax.set_xlabel("Crash year")
ax.set_xticks(data["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", color="#dddddd", linewidth=0.8)
ax.spines["left"].set_color("#999999")
ax.spines["bottom"].set_color("#999999")
ax.text(0, -0.22, "Source: NYC police-reported crash records. Counts are not adjusted for traffic volume or trip exposure; 2012 is omitted as a partial year.",
        transform=ax.transAxes, fontsize=8.5, color="#555555", va="top", wrap=True)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

share = 100 * data["crashes_with_casualty"] / data["evaluable_crashes"]
fig, ax = plt.subplots(figsize=(10.5, 6.3))
ax.plot(data["year"], share, color="#175cd3", linewidth=2.8, marker="o", markersize=5)
ax.set_title("Share of NYC weekday rush-hour crashes with casualties", loc="left", fontsize=16, pad=31)
ax.text(0, 1.02, "Crashes with ≥1 person injured or killed ÷ crashes with both outcome fields recorded · 2013–2024",
        transform=ax.transAxes, fontsize=10.5, color="#444444", va="bottom")
ax.set_ylabel("Share of evaluable rush-hour crashes (%)")
ax.set_xlabel("Crash year")
ax.set_xticks(data["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", color="#dddddd", linewidth=0.8)
ax.spines["left"].set_color("#999999")
ax.spines["bottom"].set_color("#999999")
ax.text(0, -0.22, "Rush hour: weekdays 07:00–09:59 and 16:00–18:59. Source: NYC police-reported crash records. This is a per-crash share, not risk per trip; 2012 is omitted as a partial year.",
        transform=ax.transAxes, fontsize=8.5, color="#555555", va="top", wrap=True)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
