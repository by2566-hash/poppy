"""Compute and plot the two final rush-hour crash framings in plan_1 and plan_2."""
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
path = str(DATA).replace("'", "''")
con = duckdb.connect()
con.execute(f"""
    CREATE VIEW crashes AS
    SELECT crash_date, crash_time, number_of_persons_injured, number_of_persons_killed
    FROM read_parquet('{path}')
""")

WHERE = """
    crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    AND ((crash_time >= TIME '07:00:00' AND crash_time < TIME '10:00:00')
         OR (crash_time >= TIME '16:00:00' AND crash_time < TIME '19:00:00'))
    AND number_of_persons_injured IS NOT NULL
    AND number_of_persons_killed IS NOT NULL
"""

crash_share = con.execute(f"""
    SELECT year(crash_date)::INTEGER AS year,
           count(*)::BIGINT AS denominator_crashes,
           sum(CASE WHEN number_of_persons_injured > 0 OR number_of_persons_killed > 0
                    THEN 1 ELSE 0 END)::BIGINT AS injury_or_death_crashes
    FROM crashes
    WHERE {WHERE}
    GROUP BY year
    ORDER BY year
""").df()
crash_share["percent_of_crashes_with_injury_or_death"] = (
    100 * crash_share["injury_or_death_crashes"] / crash_share["denominator_crashes"]
)
crash_share.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")

casualty_rate = con.execute(f"""
    SELECT year(crash_date)::INTEGER AS year,
           count(*)::BIGINT AS denominator_crashes,
           sum(number_of_persons_injured)::BIGINT AS persons_injured,
           sum(number_of_persons_killed)::BIGINT AS persons_killed
    FROM crashes
    WHERE {WHERE}
    GROUP BY year
    ORDER BY year
""").df()
casualty_rate["reported_injuries_and_deaths"] = (
    casualty_rate["persons_injured"] + casualty_rate["persons_killed"]
)
casualty_rate["injured_and_killed_per_1000_crashes"] = (
    1000 * casualty_rate["reported_injuries_and_deaths"] / casualty_rate["denominator_crashes"]
)
casualty_rate.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

note = ("All days; 07:00–10:00 and 16:00–19:00; 2013–2025. "
        "Rows missing either count excluded; no traffic-volume adjustment. "
        "Denominator fell by 36,857 from 2019 to 2020.")
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})

fig, ax = plt.subplots(figsize=(10.5, 6.2), constrained_layout=True)
ax.plot(crash_share["year"], crash_share["percent_of_crashes_with_injury_or_death"],
        color="#176B87", linewidth=2.8, marker="o", markersize=5)
ax.set_title("Share of valid rush-hour NYC crashes with reported injury or death\n"
             "Crashes at any location, all days; 07:00–10:00 / 16:00–19:00; 2013–2025",
             loc="left", fontsize=14, fontweight="bold", pad=17)
ax.set_ylabel("Crashes with ≥1 person injured or killed (%)")
ax.set_ylim(0, 50)
ax.set_xlabel("Crash year")
ax.set_xticks(crash_share["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", color="#d9e1e5", linewidth=0.8)
ax.spines[["top", "right"]].set_visible(False)
ax.text(0, -0.23, note, transform=ax.transAxes, fontsize=8.5, color="#48545a", va="top")
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10.5, 6.2), constrained_layout=True)
ax.plot(casualty_rate["year"], casualty_rate["injured_and_killed_per_1000_crashes"],
        color="#B24C34", linewidth=2.8, marker="o", markersize=5)
ax.set_title("Reported people injured and killed per 1,000 valid rush-hour NYC crashes\n"
             "Crashes at any location, all days; 07:00–10:00 / 16:00–19:00; 2013–2025",
             loc="left", fontsize=14, fontweight="bold", pad=17)
ax.set_ylabel("Reported people injured + killed per 1,000 crashes")
ax.set_ylim(0, 650)
ax.set_xlabel("Crash year")
ax.set_xticks(casualty_rate["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", color="#d9e1e5", linewidth=0.8)
ax.spines[["top", "right"]].set_visible(False)
ax.text(0, -0.23, note, transform=ax.transAxes, fontsize=8.5, color="#48545a", va="top")
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
