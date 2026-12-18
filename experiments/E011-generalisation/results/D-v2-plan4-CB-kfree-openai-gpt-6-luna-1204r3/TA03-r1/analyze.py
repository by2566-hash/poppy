from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent

speed_clause = " OR ".join(
    f"contributing_factor_vehicle_{i} = 'Unsafe Speed'" for i in range(1, 6)
)
con = duckdb.connect()
annual = con.execute(
    f"""
    WITH crashes AS (
      SELECT year(crash_date) AS year,
             ({speed_clause}) AS speed_attributed,
             number_of_persons_injured,
             number_of_persons_killed
      FROM read_parquet(?)
      WHERE crash_date >= DATE '2013-01-01'
        AND crash_date < DATE '2026-01-01'
    )
    SELECT year,
           count(*) AS all_crashes,
           count(*) FILTER (WHERE speed_attributed) AS speed_crashes,
           sum(number_of_persons_injured) AS all_injured,
           sum(number_of_persons_killed) AS all_killed,
           sum(number_of_persons_injured) FILTER (WHERE speed_attributed) AS speed_injured,
           sum(number_of_persons_killed) FILTER (WHERE speed_attributed) AS speed_killed
    FROM crashes
    GROUP BY year
    ORDER BY year
    """,
    [str(DATA)],
).fetchdf()
con.close()

annual["speed_crash_share_pct"] = 100 * annual.speed_crashes / annual.all_crashes
annual["all_casualties"] = annual.all_injured.fillna(0) + annual.all_killed.fillna(0)
annual["speed_casualties"] = annual.speed_injured.fillna(0) + annual.speed_killed.fillna(0)
annual["all_casualties"] = annual.all_casualties.astype("int64")
annual["speed_casualties"] = annual.speed_casualties.astype("int64")
annual["speed_casualty_share_pct"] = 100 * annual.speed_casualties / annual.all_casualties


def style_axis(ax, ylabel):
    ax.set_xlabel("Calendar year")
    ax.set_ylabel(ylabel)
    ax.grid(axis="y", color="#d8dee8", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xticks(annual.year)
    ax.tick_params(axis="x", rotation=45)
    ax.margins(x=0.02)


fig, ax = plt.subplots(figsize=(10.5, 5.8), constrained_layout=True)
ax.plot(annual.year, annual.speed_crashes, color="#b5473c", marker="o", linewidth=2.5)
style_axis(ax, "Crashes")
ax.set_title("NYC crashes with police-recorded Unsafe Speed, 2013–2025", loc="left", fontsize=15, weight="bold", pad=18)
ax.text(0, 1.02, "One crash counted once if any of five factor fields exactly says ‘Unsafe Speed’; not all speeding involvement or proof of causation.",
        transform=ax.transAxes, fontsize=9.2, color="#465263", va="bottom")
ax.text(0.99, 0.02, "2015–2016 jump is unexplained; may reflect reporting/classification changes.", transform=ax.transAxes,
        ha="right", va="bottom", fontsize=8.2, color="#465263", bbox={"facecolor": "white", "alpha": 0.85, "edgecolor": "none"})
fig.savefig(OUT / "option_1.png", dpi=180)
plt.close(fig)
annual[["year", "speed_crashes"]].rename(
    columns={"speed_crashes": "crashes_with_unsafe_speed_recorded"}
).to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(10.5, 5.8), constrained_layout=True)
ax.plot(annual.year, annual.speed_crash_share_pct, color="#356c9a", marker="o", linewidth=2.5)
style_axis(ax, "Share of all crashes (%)")
ax.set_ylim(bottom=0)
ax.set_title("Share of NYC police-reported crashes labeled Unsafe Speed, 2013–2025", loc="left", fontsize=15, weight="bold", pad=18)
ax.text(0, 1.02, "Numerator: exact label in any of five factor fields; denominator: all crash rows, including unknown factor values; not a direct speed measure.",
        transform=ax.transAxes, fontsize=9.2, color="#465263", va="bottom")
ax.text(0.99, 0.02, "2015–2016 jump is unexplained; may reflect reporting/classification changes.", transform=ax.transAxes,
        ha="right", va="bottom", fontsize=8.2, color="#465263", bbox={"facecolor": "white", "alpha": 0.85, "edgecolor": "none"})
fig.savefig(OUT / "option_2.png", dpi=180)
plt.close(fig)
annual[["year", "speed_crashes", "all_crashes", "speed_crash_share_pct"]].rename(
    columns={
        "speed_crashes": "crashes_with_unsafe_speed_recorded",
        "all_crashes": "all_police_reported_crashes",
        "speed_crash_share_pct": "share_pct",
    }
).to_csv(OUT / "values_2.csv", index=False)

fig, ax = plt.subplots(figsize=(10.5, 5.8), constrained_layout=True)
ax.plot(annual.year, annual.speed_casualty_share_pct, color="#6a5a9e", marker="o", linewidth=2.5)
style_axis(ax, "Share of recorded injuries and deaths (%)")
ax.set_ylim(bottom=0)
ax.set_title("Share of recorded NYC crash casualties in Unsafe Speed-labeled crashes, 2013–2025", loc="left", fontsize=14, weight="bold", pad=18)
ax.text(0, 1.02, "Casualties are summed injuries plus deaths; NULL values are omitted; association with a labeled crash does not establish cause.",
        transform=ax.transAxes, fontsize=9.2, color="#465263", va="bottom")
ax.text(0.99, 0.02, "2015–2016 jump is unexplained; may reflect reporting/classification changes.", transform=ax.transAxes,
        ha="right", va="bottom", fontsize=8.2, color="#465263", bbox={"facecolor": "white", "alpha": 0.85, "edgecolor": "none"})
fig.savefig(OUT / "option_3.png", dpi=180)
plt.close(fig)
annual[["year", "speed_casualties", "all_casualties", "speed_casualty_share_pct"]].rename(
    columns={
        "speed_casualties": "known_injuries_and_deaths_in_unsafe_speed_labeled_crashes",
        "all_casualties": "all_known_injuries_and_deaths",
        "speed_casualty_share_pct": "share_pct",
    }
).to_csv(OUT / "values_3.csv", index=False)
