from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = (ROOT / "data" / "crashes.parquet").as_posix().replace("'", "''")
con = duckdb.connect()
df = con.execute(
    f"""SELECT crash_date, crash_time, number_of_pedestrians_injured AS ped_injured,
                  number_of_pedestrians_killed AS ped_killed
         FROM read_parquet('{DATA}')
         WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
           AND crash_date IS NOT NULL AND crash_time IS NOT NULL
           AND number_of_pedestrians_injured IS NOT NULL
           AND number_of_pedestrians_killed IS NOT NULL"""
).df()

df["dow"] = df["crash_date"].dt.dayofweek
df["hour"] = df["crash_time"].map(lambda value: value.hour)
df["weekend"] = df["dow"].isin([5, 6])
df["exact_midnight"] = df["crash_time"].map(lambda value: value.hour == 0 and value.minute == 0 and value.second == 0)


def time_group(row):
    if row.exact_midnight:
        return "Weekend — exactly 00:00" if row.weekend else "Weekday — exactly 00:00"
    if row.hour in (22, 23, 0, 1, 2, 3, 4, 5):
        return "Weekend — other late-night" if row.weekend else "Weekday — other late-night"
    return "Weekend — other hours" if row.weekend else "Weekday — other hours"


df["time_group"] = df.apply(time_group, axis=1)
group_order = [
    "Weekend — other late-night",
    "Weekend — exactly 00:00",
    "Weekend — other hours",
    "Weekday — other late-night",
    "Weekday — exactly 00:00",
    "Weekday — other hours",
]
df["ped_casualties"] = df["ped_injured"] + df["ped_killed"]
df["crash_with_ped_casualty"] = df["ped_casualties"] > 0
grouped = (
    df.groupby("time_group", observed=False)
    .agg(
        crash_rows=("crash_date", "size"),
        pedestrian_injuries=("ped_injured", "sum"),
        pedestrian_deaths=("ped_killed", "sum"),
        pedestrian_casualties=("ped_casualties", "sum"),
        crashes_with_pedestrian_casualty=("crash_with_ped_casualty", "sum"),
    )
    .reindex(group_order)
    .reset_index()
)
grouped["casualties_per_crash"] = grouped["pedestrian_casualties"] / grouped["crash_rows"]
grouped["crash_share_with_ped_casualty_percent"] = (
    grouped["crashes_with_pedestrian_casualty"] / grouped["crash_rows"] * 100
)

plans = {
    1: {
        "metric_col": "pedestrian_casualties",
        "metric_label": "Pedestrians injured + killed (count)",
        "title": "Pedestrian injuries + deaths by crash time in NYC police-reported crashes, 2013–2025",
        "subtitle": "Reported casualties, not risk per pedestrian trip; exact 00:00 timestamps separated as possible defaults.",
        "x_label": "Pedestrian injuries plus deaths",
        "format": "{:,}",
    },
    2: {
        "metric_col": "casualties_per_crash",
        "metric_label": "Pedestrian casualties per police-reported crash",
        "title": "Pedestrian casualties per crash by time in NYC police-reported crashes, 2013–2025",
        "subtitle": "Crash-row denominator; not risk per pedestrian trip; exact 00:00 timestamps separated as possible defaults.",
        "x_label": "Pedestrian injuries plus deaths per crash",
        "format": "{:.4f}",
    },
    3: {
        "metric_col": "crash_share_with_ped_casualty_percent",
        "metric_label": "Police-reported crashes with pedestrian injury or death (%)",
        "title": "Share of NYC police-reported crashes with pedestrian casualties by time, 2013–2025",
        "subtitle": "Share of police-reported crashes, not risk per pedestrian trip; exact 00:00 timestamps separated as possible defaults.",
        "x_label": "Crashes with at least one pedestrian injured or killed (%)",
        "format": "{:.1f}%",
    },
}

for option_id, config in plans.items():
    output_columns = [
        "time_group",
        "crash_rows",
        "pedestrian_injuries",
        "pedestrian_deaths",
        "pedestrian_casualties",
        "crashes_with_pedestrian_casualty",
    ]
    if option_id == 2:
        output_columns.append("casualties_per_crash")
    if option_id == 3:
        output_columns.append("crash_share_with_ped_casualty_percent")
    grouped[output_columns].to_csv(OUT / f"values_{option_id}.csv", index=False)

    fig, ax = plt.subplots(figsize=(11, 5.8))
    bars = ax.barh(grouped["time_group"], grouped[config["metric_col"]], color=["#bb493b", "#d7a49d", "#5684a5", "#bb493b", "#d7a49d", "#5684a5"])
    ax.invert_yaxis()
    ax.set_title(config["title"], loc="left", fontsize=14, weight="bold", pad=34)
    ax.text(0, 1.015, config["subtitle"], transform=ax.transAxes, fontsize=9, color="#444444", va="bottom")
    ax.set_xlabel(config["x_label"])
    ax.set_ylabel("")
    ax.grid(axis="x", alpha=0.2)
    ax.set_axisbelow(True)
    xmax = max(grouped[config["metric_col"]])
    ax.set_xlim(0, xmax * 1.2 if xmax else 1)
    for bar, value in zip(bars, grouped[config["metric_col"]]):
        ax.text(bar.get_width() + xmax * 0.015, bar.get_y() + bar.get_height() / 2, config["format"].format(value), va="center", fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

print(grouped.to_string(index=False))
