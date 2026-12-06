from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


con = duckdb.connect()
data = con.execute(
    """
    SELECT
      CASE WHEN borough IS NULL OR trim(borough) = '' THEN 'Unknown' ELSE trim(borough) END AS borough,
      SUM(number_of_pedestrians_injured)::BIGINT AS pedestrian_injuries,
      SUM(number_of_persons_injured)::BIGINT AS all_person_injuries
    FROM read_parquet('data/crashes.parquet')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
      AND number_of_persons_injured IS NOT NULL
    GROUP BY 1
    """
).df()
data["percentage_pedestrian"] = 100 * data["pedestrian_injuries"] / data["all_person_injuries"]
data = data.sort_values("percentage_pedestrian", ascending=False).reset_index(drop=True)
data.to_csv("out/values_1.csv", index=False, float_format="%.6f")

fig, ax = plt.subplots(figsize=(10, 5.7))
bars = ax.barh(data["borough"], data["percentage_pedestrian"], color="#277da1")
ax.invert_yaxis()
ax.set_xlabel("Pedestrian injuries / all person injuries (%)")
ax.set_ylabel("Borough")
ax.set_title("Pedestrian share of all injured persons by borough\nNYC police-reported crashes, 2013–2025")
ax.text(
    0,
    -0.18,
    "Crash-level injury counts; 18 crashes missing persons-injured counts excluded from both sums. "
    "NULL boroughs are grouped as Unknown (659,713 date-bounded rows before that exclusion).",
    transform=ax.transAxes,
    ha="left",
    va="top",
    fontsize=8.5,
    color="#444444",
)
ax.set_xlim(0, max(data["percentage_pedestrian"]) * 1.18)
ax.grid(axis="x", linestyle=":", alpha=0.45)
ax.set_axisbelow(True)
for bar, value in zip(bars, data["percentage_pedestrian"]):
    ax.text(value + 0.12, bar.get_y() + bar.get_height() / 2, f"{value:.1f}%", va="center", fontsize=9)
fig.tight_layout(rect=[0, 0.06, 1, 1])
fig.savefig("out/option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print(data.to_string(index=False))
