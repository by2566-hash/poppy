import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"

con = duckdb.connect()
con.from_parquet(str(DATA)).create_view("crashes")

counts = con.execute(
    """SELECT year(crash_date)::INTEGER AS year, count(*)::BIGINT AS crash_rows
       FROM crashes
       WHERE crash_date >= DATE '2013-01-01' AND crash_date <= DATE '2025-12-31'
       GROUP BY year ORDER BY year"""
).df()
counts.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(counts["year"], counts["crash_rows"], color="#276FBF", marker="o", linewidth=2.4)
ax.set_title("Annual police-reported motor vehicle crash rows in NYC, 2013–2025", pad=15, weight="bold")
ax.set_xlabel("Calendar year of crash")
ax.set_ylabel("Crash rows")
ax.set_xticks(counts["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.5, 0.025, "Crash-record volume only—not a rain-specific risk measure; no weather or travel-exposure data.",
         ha="center", fontsize=9, color="#444444")
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

any_slippery = " OR ".join(
    f"lower(trim(coalesce(contributing_factor_vehicle_{i}, ''))) = 'pavement slippery'"
    for i in range(1, 6)
)
proxy = con.execute(
    f"""SELECT year(crash_date)::INTEGER AS year,
               count(*)::BIGINT AS crash_rows_denominator,
               count(*) FILTER (WHERE {any_slippery})::BIGINT AS pavement_slippery_reported_crashes
        FROM crashes
        WHERE crash_date >= DATE '2013-01-01' AND crash_date <= DATE '2025-12-31'
        GROUP BY year ORDER BY year"""
).df()
proxy["share_percent"] = proxy["pavement_slippery_reported_crashes"] / proxy["crash_rows_denominator"] * 100
proxy.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(proxy["year"], proxy["share_percent"], color="#D17A22", marker="o", linewidth=2.4)
ax.set_title("Share of police-reported NYC motor-vehicle crashes with ‘Pavement Slippery’, 2013–2025", pad=15, weight="bold")
ax.set_xlabel("Calendar year of crash")
ax.set_ylabel("Share of all dated crash rows (%)")
ax.set_xticks(proxy["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.5, 0.025, "Reported factor is only a surface-condition proxy, not observed rain; no travel-exposure denominator.",
         ha="center", fontsize=9, color="#444444")
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
