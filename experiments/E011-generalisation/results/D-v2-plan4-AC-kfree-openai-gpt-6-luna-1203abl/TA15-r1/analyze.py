from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
PARQUET = str(ROOT / "data" / "crashes.parquet").replace("'", "''")

con = duckdb.connect()
query = f"""
WITH eligible AS (
    SELECT
        crash_date,
        crash_time,
        number_of_pedestrians_injured,
        number_of_pedestrians_killed,
        CASE WHEN dayofweek(crash_date) IN (0, 6) THEN 'Weekend' ELSE 'Weekday' END AS day_group,
        CASE WHEN crash_time >= TIME '22:00:00' OR crash_time < TIME '04:00:00'
             THEN 'Late night' ELSE 'Other hours' END AS hour_group
    FROM read_parquet('{PARQUET}')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
      AND isfinite(crash_date)
      AND crash_time IS NOT NULL
      AND number_of_pedestrians_injured IS NOT NULL
      AND number_of_pedestrians_killed IS NOT NULL
), grouped AS (
    SELECT
        CASE
            WHEN day_group = 'Weekend' AND hour_group = 'Late night' THEN 'Weekend late night'
            WHEN day_group = 'Weekend' THEN 'Weekend other hours'
            WHEN hour_group = 'Late night' THEN 'Weekday late night'
            ELSE 'Weekday other hours'
        END AS time_category,
        count(*) AS eligible_crashes,
        sum(number_of_pedestrians_injured + number_of_pedestrians_killed) AS pedestrian_casualties,
        sum(number_of_pedestrians_killed) AS pedestrian_deaths,
        sum(CASE WHEN number_of_pedestrians_injured + number_of_pedestrians_killed > 0 THEN 1 ELSE 0 END) AS casualty_crashes
    FROM eligible
    GROUP BY time_category
)
SELECT * FROM grouped
ORDER BY CASE time_category
    WHEN 'Weekend late night' THEN 1
    WHEN 'Weekend other hours' THEN 2
    WHEN 'Weekday late night' THEN 3
    ELSE 4 END
"""
data = con.execute(query).df()

categories = ["Weekend late night", "Weekend other hours", "Weekday late night", "Weekday other hours"]
data = data.set_index("time_category").reindex(categories).reset_index()
data["casualty_crash_share_per_100"] = data["casualty_crashes"] / data["eligible_crashes"] * 100

common_limitation = (
    "Complete years 2013–2025; partial 2012 and 2026 excluded. Not exposure-adjusted: "
    "pedestrian trips are unavailable. Midnight timestamps are retained in late night and may include defaults."
)

for option_id in (1, 2, 3):
    path = OUT / f"values_{option_id}.csv"
    if option_id == 1:
        value_col = "pedestrian_casualties"
        title = "Reported pedestrian injuries + deaths by time category"
        subtitle = "Absolute casualty count in NYC police-reported crashes, 2013–2025"
        axis_label = "Recorded pedestrian casualties (injured + killed)"
        measure_name = "pedestrian_casualties"
    elif option_id == 2:
        value_col = "pedestrian_deaths"
        title = "Reported pedestrian deaths by time category"
        subtitle = "Absolute death count in NYC police-reported crashes, 2013–2025"
        axis_label = "Recorded pedestrian deaths"
        measure_name = "pedestrian_deaths"
    else:
        value_col = "casualty_crash_share_per_100"
        title = "Crashes with a pedestrian casualty by time category"
        subtitle = "Share of eligible NYC police-reported crashes, 2013–2025"
        axis_label = "Crashes with ≥1 recorded pedestrian injury/death per 100 crashes"
        measure_name = "casualty_crash_share_per_100"

    if option_id == 1:
        out_data = data[["time_category", "eligible_crashes", "pedestrian_casualties"]].copy()
    elif option_id == 2:
        out_data = data[["time_category", "eligible_crashes", "pedestrian_deaths"]].copy()
    else:
        out_data = data[["time_category", "casualty_crash_share_per_100", "casualty_crashes", "eligible_crashes"]].copy()
        out_data = out_data.rename(columns={"casualty_crashes": "numerator", "eligible_crashes": "denominator"})
    out_data.to_csv(path, index=False)

    fig, ax = plt.subplots(figsize=(11, 6.1))
    vals = data[value_col].astype(float)
    colors = ["#b42318", "#7f9db9", "#7f9db9", "#7f9db9"]
    bars = ax.barh(categories, vals, color=colors, height=0.63)
    ax.invert_yaxis()
    ax.set_title(title, loc="left", fontsize=17, weight="bold", pad=28)
    ax.text(0, 1.015, subtitle, transform=ax.transAxes, fontsize=10.5, color="#414b56", va="bottom")
    ax.set_xlabel(axis_label, fontsize=10)
    ax.set_ylabel("")
    ax.grid(axis="x", color="#d8dde3", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#aab2bd")
    ax.tick_params(axis="y", length=0, labelsize=11)
    ax.tick_params(axis="x", colors="#414b56")
    ax.set_xlim(0, max(vals) * 1.19 if max(vals) else 1)
    for bar, value in zip(bars, vals):
        label = f"{value:,.1f}" if option_id == 3 else f"{value:,.0f}"
        ax.text(value + max(vals) * 0.014, bar.get_y() + bar.get_height() / 2, label,
                va="center", ha="left", fontsize=10, weight="bold", color="#202833")
    fig.text(0.125, 0.025, common_limitation, ha="left", fontsize=8.2, color="#515b66", wrap=True)
    fig.tight_layout(rect=(0.0, 0.075, 1.0, 1.0))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)

print("Saved option_1.png–option_3.png and values_1.csv–values_3.csv")
print(data.to_string(index=False))
