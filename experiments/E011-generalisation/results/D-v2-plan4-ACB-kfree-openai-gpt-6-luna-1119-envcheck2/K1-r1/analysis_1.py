from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"

values = duckdb.connect().execute(
    """
    SELECT
        year(crash_date) AS crash_year,
        sum(number_of_pedestrians_killed)::BIGINT AS pedestrian_fatalities
    FROM read_parquet(?)
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY crash_year
    ORDER BY crash_year
    """,
    [str(DATA)],
).df()
values.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.bar(values["crash_year"].astype(str), values["pedestrian_fatalities"], color="#2878A5")
ax.set_title(
    "Annual pedestrian fatalities recorded in NYC police-reported motor vehicle crashes\n"
    "2013–2025 | Counts reflect the pedestrian-killed field in crash records",
    loc="left",
    fontsize=13,
    pad=14,
)
ax.set_xlabel("Calendar year of crash")
ax.set_ylabel("Pedestrian fatalities recorded (people)")
ax.grid(axis="y", alpha=0.25)
ax.set_axisbelow(True)
ax.spines[["top", "right"]].set_visible(False)
for label in ax.get_xticklabels():
    label.set_rotation(45)
    label.set_ha("right")
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)
