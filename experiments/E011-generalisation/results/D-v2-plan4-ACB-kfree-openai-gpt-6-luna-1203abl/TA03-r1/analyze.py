from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
data_path = str(DATA).replace("'", "''")

con = duckdb.connect()
query = f"""
WITH crashes AS (
    SELECT crash_date,
           contributing_factor_vehicle_1,
           contributing_factor_vehicle_2,
           contributing_factor_vehicle_3,
           contributing_factor_vehicle_4,
           contributing_factor_vehicle_5,
           (
               lower(trim(coalesce(contributing_factor_vehicle_1, ''))) = 'unsafe speed' OR
               lower(trim(coalesce(contributing_factor_vehicle_2, ''))) = 'unsafe speed' OR
               lower(trim(coalesce(contributing_factor_vehicle_3, ''))) = 'unsafe speed' OR
               lower(trim(coalesce(contributing_factor_vehicle_4, ''))) = 'unsafe speed' OR
               lower(trim(coalesce(contributing_factor_vehicle_5, ''))) = 'unsafe speed'
           ) AS unsafe_speed_recorded
    FROM read_parquet('{data_path}')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
)
SELECT EXTRACT(year FROM crash_date)::INTEGER AS year,
       COUNT(*)::BIGINT AS crash_records,
       COUNT(*) FILTER (WHERE unsafe_speed_recorded)::BIGINT AS unsafe_speed_crashes,
       100.0 * COUNT(*) FILTER (WHERE unsafe_speed_recorded) / COUNT(*) AS unsafe_speed_share_percent
FROM crashes
GROUP BY 1
ORDER BY 1
"""
data = con.execute(query).df()
assert data["year"].tolist() == list(range(2013, 2026))

for option_id in (1, 2):
    data.to_csv(OUT / f"values_{option_id}.csv", index=False, float_format="%.6f")

plt.rcParams.update({"font.size": 10, "axes.titleweight": "bold"})

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(data["year"], data["unsafe_speed_crashes"], color="#176B87", marker="o", linewidth=2.4)
ax.set_title("Annual count of crashes with Unsafe Speed recorded\nNYC police-reported crashes, 2013–2025", loc="left", fontsize=14, pad=18)
ax.text(0, 1.015, "Slot-1 factor is unknown/unspecified in 119,377 crashes (2013) vs 22,619 (2025); completeness changes over time.", transform=ax.transAxes, color="#555555", fontsize=9)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash records")
ax.set_xticks(data["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(data["year"], data["unsafe_speed_share_percent"], color="#A44A3F", marker="o", linewidth=2.4)
ax.set_title("Share of crashes with Unsafe Speed recorded\nNYC police-reported crashes, 2013–2025", loc="left", fontsize=14, pad=18)
ax.text(0, 1.015, "All crash records form the denominator; slot-1 unknown/unspecified: 119,377 (2013) vs 22,619 (2025).", transform=ax.transAxes, color="#555555", fontsize=9)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash records with Unsafe Speed recorded (%)")
ax.set_xticks(data["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
