from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]

con = duckdb.connect()
query = """
    SELECT
        month(crash_date) AS month_number,
        count(*) FILTER (
            WHERE number_of_pedestrians_injured > 0
               OR number_of_pedestrians_killed > 0
        ) AS crashes
    FROM read_parquet(?)
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY month_number
    ORDER BY month_number
"""
data = con.execute(query, [str(ROOT / "data" / "crashes.parquet")]).df()
data = (
    data.set_index("month_number")
    .reindex(range(1, 13), fill_value=0)
    .rename_axis("month_number")
    .reset_index()
)
data["calendar_month"] = data["month_number"].map(dict(enumerate(MONTHS, 1)))
data = data[["month_number", "calendar_month", "crashes"]]
data.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(12, 6.5))
bars = ax.bar(data["calendar_month"], data["crashes"], color="#2878B5")
ax.bar_label(bars, labels=[f"{v:,.0f}" for v in data["crashes"]], padding=3, fontsize=8)
ax.set_title(
    "Crashes with ≥1 pedestrian injured or killed\n"
    "NYC police-reported crashes, 2013–2025 pooled",
    fontsize=15,
    pad=17,
)
ax.text(
    0.5,
    1.01,
    "Absolute counts; report volumes vary by year (2019–2020: −98,568 rows).",
    transform=ax.transAxes,
    ha="center",
    va="bottom",
    fontsize=9,
    color="#444444",
)
ax.set_xlabel("Calendar month of crash date")
ax.set_ylabel("Qualifying crash reports (each crash counted once)")
ax.tick_params(axis="x", rotation=35)
ax.grid(axis="y", alpha=0.25)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
