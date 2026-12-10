from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


DATA = Path("data/crashes.parquet")
VALUES = Path("out/values_1.csv")
CHART = Path("out/option_1.png")

con = duckdb.connect()
rows = con.execute(
    f"""SELECT year(crash_date) AS year, count(*) AS recorded_crashes
        FROM read_parquet('{DATA.as_posix()}')
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
        GROUP BY year ORDER BY year"""
).fetchall()
values = pd.DataFrame(rows, columns=["year", "recorded_crashes"])
values.to_csv(VALUES, index=False)

fig, ax = plt.subplots(figsize=(11, 6.2))
bars = ax.bar(values["year"].astype(str), values["recorded_crashes"], color="#2f6f8f")
ax.set_title(
    "Recorded NYC motor-vehicle crashes per year, 2013–2025\n"
    "Population: police-reported crashes with crash_date in each calendar year",
    loc="left",
    fontsize=14,
    weight="bold",
    pad=14,
)
ax.text(
    0,
    1.015,
    "Limitation: no weather or rain-exposure data; annual counts cannot measure rain-related risk.",
    transform=ax.transAxes,
    fontsize=9.5,
    color="#555555",
)
ax.set_ylabel("Recorded crashes (count)")
ax.set_xlabel("Calendar year")
ax.grid(axis="y", color="#d9d9d9", linewidth=0.7)
ax.set_axisbelow(True)
ax.spines[["top", "right"]].set_visible(False)
ax.bar_label(bars, labels=[f"{v:,}" for v in values["recorded_crashes"]], padding=3, fontsize=8)
ax.margins(y=0.12)
fig.tight_layout()
fig.savefig(CHART, dpi=180, bbox_inches="tight")
plt.close(fig)
