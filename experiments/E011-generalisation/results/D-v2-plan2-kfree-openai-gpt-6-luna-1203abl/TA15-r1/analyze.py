from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
OUT.mkdir(exist_ok=True)

TIME_ORDER = ["Late night (22:00–03:59)", "Morning (04:00–09:59)", "Daytime (10:00–15:59)", "Evening (16:00–21:59)"]
DAY_ORDER = ["Weekday", "Weekend"]
METRICS = {
    1: ("number_of_pedestrians_injured", "pedestrian injuries", "Pedestrian injuries"),
    2: ("number_of_pedestrians_killed", "pedestrian deaths", "Pedestrian deaths"),
}

con = duckdb.connect()
source = f"read_parquet('{DATA.as_posix()}')"

for option_id, (outcome, metric_name, metric_title) in METRICS.items():
    sql = f"""
    WITH grouped AS (
      SELECT
        CASE WHEN DAYOFWEEK(crash_date) IN (0, 6) THEN 'Weekend' ELSE 'Weekday' END AS day_type,
        CASE
          WHEN HOUR(crash_time) >= 22 OR HOUR(crash_time) <= 3 THEN 'Late night (22:00–03:59)'
          WHEN HOUR(crash_time) BETWEEN 4 AND 9 THEN 'Morning (04:00–09:59)'
          WHEN HOUR(crash_time) BETWEEN 10 AND 15 THEN 'Daytime (10:00–15:59)'
          ELSE 'Evening (16:00–21:59)'
        END AS time_band,
        SUM({outcome}) AS value
      FROM {source}
      WHERE YEAR(crash_date) BETWEEN 2013 AND 2025
        AND crash_date IS NOT NULL
        AND crash_time IS NOT NULL
      GROUP BY day_type, time_band
    )
    SELECT * FROM grouped
    """
    result = con.execute(sql).fetchdf()
    result["day_type"] = pd.Categorical(result["day_type"], DAY_ORDER, ordered=True)
    result["time_band"] = pd.Categorical(result["time_band"], TIME_ORDER, ordered=True)
    result = result.sort_values(["time_band", "day_type"]).reset_index(drop=True)
    result["value"] = result["value"].astype("int64")
    result.insert(0, "metric", metric_name)
    result.to_csv(OUT / f"values_{option_id}.csv", index=False)

    fig, ax = plt.subplots(figsize=(11.5, 6.8))
    x = np.arange(len(TIME_ORDER))
    width = 0.34
    palette = {"Weekday": "#4477AA", "Weekend": "#EE7733"}
    for offset, day_type in zip([-width / 2, width / 2], DAY_ORDER):
        values = [
            int(result.loc[(result["day_type"] == day_type) & (result["time_band"] == band), "value"].iloc[0])
            for band in TIME_ORDER
        ]
        bars = ax.bar(x + offset, values, width, label=day_type, color=palette[day_type], zorder=3)
        ax.bar_label(bars, labels=[f"{v:,}" for v in values], padding=3, fontsize=9)

    ax.set_xticks(x, TIME_ORDER)
    ax.set_ylabel(f"Recorded {metric_name} (count)")
    ax.set_title(f"{metric_title} in police-reported NYC motor-vehicle crashes\n2013–2025 · all NYC boroughs", loc="left", fontsize=16, weight="bold", pad=16)
    ax.text(
        0,
        1.02,
        "Counts by crash weekday and six-hour clock-time band; weekend = Saturday/Sunday by crash date.",
        transform=ax.transAxes,
        fontsize=10,
        color="#444444",
        va="bottom",
    )
    ax.text(
        0,
        -0.19,
        "Counts show recorded harm, not pedestrian risk per trip or hour (pedestrian exposure is unavailable). "
        "Late night = 22:00–03:59; after-midnight crashes use their calendar crash date. 2012 and 2026 partial years excluded.",
        transform=ax.transAxes,
        fontsize=9,
        color="#555555",
        va="top",
        wrap=True,
    )
    ax.legend(frameon=False, loc="upper left", ncol=2)
    ax.grid(axis="y", color="#dddddd", linewidth=0.8, zorder=0)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_axisbelow(True)
    ax.set_ylim(0, max(int(value) for value in result["value"]) * 1.16)
    fig.subplots_adjust(left=0.1, right=0.98, top=0.82, bottom=0.26)
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

con.close()
