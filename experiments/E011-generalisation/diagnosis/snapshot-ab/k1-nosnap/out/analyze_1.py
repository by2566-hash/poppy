from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "crashes.parquet"

con = duckdb.connect()
data_path = str(DATA).replace("'", "''")
values = con.execute(
    f"""
    SELECT EXTRACT(year FROM crash_date)::INTEGER AS year,
           SUM(number_of_pedestrians_killed)::BIGINT AS pedestrians_killed
    FROM read_parquet('{data_path}')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY year
    ORDER BY year
    """
).df()
con.close()

values["year"] = values["year"].astype(int)
values["pedestrians_killed"] = values["pedestrians_killed"].astype("int64")
values.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(11, 6))
bars = ax.bar(values["year"].astype(str), values["pedestrians_killed"], color="#2878B5")
ax.set_title(
    "Pedestrians killed in NYC police-reported motor vehicle crashes, 2013–2025",
    fontsize=14,
    pad=17,
)
ax.text(
    0.5,
    1.01,
    "Annual sum of recorded pedestrian deaths; reporting completeness is not independently verified",
    transform=ax.transAxes,
    ha="center",
    va="bottom",
    fontsize=9,
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Pedestrians killed (count)")
ax.bar_label(bars, fmt="%d", padding=3, fontsize=8)
ax.set_ylim(0, values["pedestrians_killed"].max() * 1.13)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)
