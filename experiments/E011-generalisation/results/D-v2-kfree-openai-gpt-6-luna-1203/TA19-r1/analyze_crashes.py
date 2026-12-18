from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

DATA = "data/crashes.parquet"
OUT = Path("out")
OUT.mkdir(exist_ok=True)
con = duckdb.connect()

print("Rows/date range:", con.execute(
    "SELECT count(*), min(crash_date), max(crash_date) FROM read_parquet(?)", [DATA]
).fetchone())

sql = """
    WITH pedestrian_crashes AS (
        SELECT collision_id,
               number_of_pedestrians_injured AS ped_injured,
               number_of_pedestrians_killed AS ped_killed,
               list_distinct(list_transform(list_filter([
                   contributing_factor_vehicle_1, contributing_factor_vehicle_2,
                   contributing_factor_vehicle_3, contributing_factor_vehicle_4,
                   contributing_factor_vehicle_5
               ], x -> x IS NOT NULL AND trim(x) <> ''), x -> trim(x))) AS factors
        FROM read_parquet(?)
        WHERE number_of_pedestrians_injured + number_of_pedestrians_killed > 0
    ), attributed AS (
        SELECT collision_id, ped_injured, ped_killed, factor
        FROM pedestrian_crashes, UNNEST(factors) AS u(factor)
        UNION ALL
        SELECT collision_id, ped_injured, ped_killed, '[No factor reported]' AS factor
        FROM pedestrian_crashes
        WHERE len(factors) = 0
    )
    SELECT factor,
           count(*) AS pedestrian_crash_count,
           sum(ped_injured) AS pedestrian_injuries,
           sum(ped_killed) AS pedestrian_deaths,
           sum(ped_injured + ped_killed) AS pedestrian_casualties,
           100.0 * sum(ped_killed) / nullif(sum(ped_injured + ped_killed), 0) AS share_casualties_killed_pct
    FROM attributed
    GROUP BY factor
"""
values = con.execute(sql, [DATA]).fetchdf()
values = values.sort_values("pedestrian_casualties", ascending=False).reset_index(drop=True)
values["pedestrian_crash_count"] = values["pedestrian_crash_count"].astype(int)
values["pedestrian_injuries"] = values["pedestrian_injuries"].astype(int)
values["pedestrian_deaths"] = values["pedestrian_deaths"].astype(int)
values["pedestrian_casualties"] = values["pedestrian_casualties"].astype(int)

print("Pedestrian crash-factor counts (categories can overlap):")
print(values.to_string(index=False))

plt.rcParams.update({"font.size": 10, "axes.titlesize": 14, "axes.labelsize": 11})

def horizontal_chart(frame, value_col, title, xlabel, filename, value_format="{:,.0f}"):
    frame = frame.sort_values(value_col, ascending=True)
    height = max(5, 0.42 * len(frame) + 1.5)
    fig, ax = plt.subplots(figsize=(10, height))
    bars = ax.barh(frame["factor"], frame[value_col], color="#2878B5")
    ax.bar_label(bars, labels=[value_format.format(x) for x in frame[value_col]], padding=4)
    ax.set_title(title, loc="left", pad=14, weight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel("")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="x", alpha=0.2)
    ax.set_axisbelow(True)
    ax.margins(x=0.18)
    fig.text(0.01, 0.01,
             "Each crash is counted once per distinct factor it lists; factor groups can overlap. "
             "Counts describe reported crashes, not per-person or per-trip risk.",
             ha="left", fontsize=8, color="#444444")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(OUT / filename, dpi=180, bbox_inches="tight")
    plt.close(fig)

# 1. Overall pedestrian injury + death count by the listed factor.
casualty_data = values.nlargest(12, "pedestrian_casualties").copy()
casualty_data[["factor", "pedestrian_crash_count", "pedestrian_injuries",
               "pedestrian_deaths", "pedestrian_casualties"]].to_csv(
    OUT / "values_1.csv", index=False)
horizontal_chart(
    casualty_data, "pedestrian_casualties",
    "Pedestrian casualties by reported contributing factor",
    "Pedestrian injuries + deaths (count)", "option_1.png")

# 2. Frequency of pedestrian-casualty crashes by factor, counting each
# distinct factor once within each crash.
crash_data = values.nlargest(12, "pedestrian_crash_count").copy()
crash_data[["factor", "pedestrian_crash_count"]].to_csv(
    OUT / "values_2.csv", index=False)
horizontal_chart(
    crash_data, "pedestrian_crash_count",
    "Pedestrian-casualty crashes by reported contributing factor",
    "Crashes with pedestrian injury or death (count)", "option_2.png")

# 3. Fatal pedestrian outcome count by factor.
death_data = values.nlargest(12, "pedestrian_deaths").copy()
death_data[["factor", "pedestrian_crash_count", "pedestrian_deaths"]].to_csv(
    OUT / "values_3.csv", index=False)
horizontal_chart(
    death_data, "pedestrian_deaths",
    "Pedestrian deaths by reported contributing factor",
    "Pedestrian deaths (count)", "option_3.png")

# 4. Fatality share of all pedestrian casualties, with a minimum group size
# to keep very small denominators from dominating the comparison.
eligible = values[values["pedestrian_casualties"] >= 500].copy()
severity_data = eligible.nlargest(10, "share_casualties_killed_pct").copy()
yield_row = values[values["factor"] == "Failure to Yield Right-of-Way"]
if not yield_row.empty and yield_row.iloc[0]["factor"] not in severity_data["factor"].values:
    severity_data = pd.concat([severity_data, yield_row], ignore_index=True)
severity_data = severity_data.sort_values("share_casualties_killed_pct", ascending=False)
severity_data[["factor", "pedestrian_crash_count", "pedestrian_injuries",
               "pedestrian_deaths", "pedestrian_casualties",
               "share_casualties_killed_pct"]].to_csv(OUT / "values_4.csv", index=False)
horizontal_chart(
    severity_data, "share_casualties_killed_pct",
    "Fatality share among pedestrian casualties by factor",
    "Deaths / (injuries + deaths), percent", "option_4.png", "{:.2f}%")

print("\nSaved plots and CSVs in", OUT)
