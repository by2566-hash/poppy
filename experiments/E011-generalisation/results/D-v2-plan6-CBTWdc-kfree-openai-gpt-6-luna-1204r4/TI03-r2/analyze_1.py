from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "crashes.parquet"

values = duckdb.query(
    """
    SELECT year(crash_date) AS year, count(*) AS crash_count
    FROM read_parquet(?)
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY year
    ORDER BY year
    """,
    params=[str(DATA)],
).df()
values["year"] = values["year"].astype(int)
values["crash_count"] = values["crash_count"].astype("int64")
values.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.8))
fig.subplots_adjust(left=0.10, right=0.98, top=0.78, bottom=0.17)
ax.plot(values["year"], values["crash_count"], marker="o", linewidth=2.4, color="#176B87")
fig.suptitle(
    "Police-reported crash count per calendar year\n"
    "All NYC crash records dated 2013–2025",
    x=0.10,
    y=0.98,
    ha="left",
    fontsize=14,
    fontweight="bold",
)
fig.text(
    0.10,
    0.865,
    "Context only: no rain/weather or traffic-exposure data; counts do not measure rainy-weather risk.",
    fontsize=9,
    color="#555555",
)
ax.set_xlabel("Calendar year of crash_date")
ax.set_ylabel("Police-reported crashes (rows)")
ax.set_ylim(bottom=0)
ax.set_xticks(values["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", color="#D9E1E5", linewidth=0.8)
ax.spines[["top", "right"]].set_visible(False)
fig.savefig(OUT / "option_1.png", dpi=180)
