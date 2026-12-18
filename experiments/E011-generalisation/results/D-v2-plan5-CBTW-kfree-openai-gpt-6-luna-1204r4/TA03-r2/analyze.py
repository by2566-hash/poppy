from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
data = str(ROOT / "data" / "crashes.parquet").replace("'", "''")
factor_fields = ", ".join(f"contributing_factor_vehicle_{i}" for i in range(1, 6))
con = duckdb.connect()
df = con.execute(
    f"""SELECT
            year(crash_date)::INTEGER AS year,
            count(*)::BIGINT AS all_crashes,
            count(*) FILTER (
                WHERE 'Unsafe Speed' IN ({factor_fields})
            )::BIGINT AS speeding_recorded_crashes
        FROM read_parquet('{data}')
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
        GROUP BY 1
        ORDER BY 1"""
).df()
df["speeding_recorded_share"] = df["speeding_recorded_crashes"] / df["all_crashes"]
df["speeding_recorded_percent"] = 100 * df["speeding_recorded_share"]
df[["year", "speeding_recorded_crashes"]].to_csv(OUT / "values_1.csv", index=False)
df[["year", "all_crashes", "speeding_recorded_crashes", "speeding_recorded_percent"]].to_csv(
    OUT / "values_2.csv", index=False
)

limitation = (
    "Recorded factor only; factor-1 missing/unknown/impossible: 45.0% (2015) vs "
    "28.0% (2016); partial 2026 excluded."
)

fig, ax = plt.subplots(figsize=(10, 5.6))
ax.plot(df["year"], df["speeding_recorded_crashes"], marker="o", linewidth=2.2, color="#b23a48")
ax.set_title(
    "Annual crashes with ‘Unsafe Speed’ recorded\n"
    "NYC police-reported motor vehicle crashes, 2013–2025",
    fontsize=14,
    pad=17,
)
ax.text(0.5, 1.015, limitation, transform=ax.transAxes, ha="center", va="bottom", fontsize=9, color="#444444")
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash rows")
ax.set_xticks(df["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.tight_layout(rect=(0, 0, 1, 0.92))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.6))
ax.plot(df["year"], df["speeding_recorded_percent"], marker="o", linewidth=2.2, color="#2364aa")
ax.set_title(
    "Share of crashes with ‘Unsafe Speed’ recorded\n"
    "NYC police-reported motor vehicle crashes, 2013–2025",
    fontsize=14,
    pad=17,
)
ax.text(0.5, 1.015, limitation, transform=ax.transAxes, ha="center", va="bottom", fontsize=9, color="#444444")
ax.set_xlabel("Crash year")
ax.set_ylabel("Share of all crash rows (%)")
ax.set_xticks(df["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.tight_layout(rect=(0, 0, 1, 0.92))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
