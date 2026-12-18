from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
parquet_path = str(PARQUET).replace("'", "''")

con = duckdb.connect()
annual = con.execute(
    f"""
    WITH yearly AS (
        SELECT year(crash_date) AS year,
               count(*) AS crash_rows,
               count(*) FILTER (
                   WHERE upper(trim(coalesce(contributing_factor_vehicle_1, ''))) = 'UNSAFE SPEED'
                      OR upper(trim(coalesce(contributing_factor_vehicle_2, ''))) = 'UNSAFE SPEED'
                      OR upper(trim(coalesce(contributing_factor_vehicle_3, ''))) = 'UNSAFE SPEED'
                      OR upper(trim(coalesce(contributing_factor_vehicle_4, ''))) = 'UNSAFE SPEED'
                      OR upper(trim(coalesce(contributing_factor_vehicle_5, ''))) = 'UNSAFE SPEED'
               ) AS speeding_tagged_crashes
        FROM read_parquet('{parquet_path}')
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
        GROUP BY year
    )
    SELECT year, crash_rows, speeding_tagged_crashes,
           100.0 * speeding_tagged_crashes / crash_rows AS speeding_tag_share_pct
    FROM yearly
    ORDER BY year
    """
).fetchdf()

if annual["year"].tolist() != list(range(2013, 2026)):
    raise ValueError("Expected complete-year rows for 2013 through 2025")

annual["year"] = annual["year"].astype(int)
annual[["year", "crash_rows", "speeding_tagged_crashes", "speeding_tag_share_pct"]].to_csv(
    OUT / "values_1.csv", index=False
)
annual[["year", "crash_rows", "speeding_tagged_crashes", "speeding_tag_share_pct"]].to_csv(
    OUT / "values_2.csv", index=False
)

plt.style.use("seaborn-v0_8-whitegrid")

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(annual["year"], annual["speeding_tagged_crashes"], marker="o", linewidth=2.4, color="#b23a48")
ax.set_title("Annual crashes tagged ‘Unsafe Speed’ — all NYC police-reported crashes, 2013–2025", loc="left", fontsize=14, weight="bold", pad=30)
ax.text(
    0, 1.02,
    "Raw crash count; a tag is present if any of five contributing-factor fields says Unsafe Speed. Missing/Unspecified factors count as no explicit tag; 2026 is partial and excluded.",
    transform=ax.transAxes, fontsize=8.5, color="#444444", va="bottom"
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crashes with an Unsafe Speed tag")
ax.set_xticks(annual["year"])
ax.tick_params(axis="x", rotation=45)
ax.set_xlim(2012.7, 2025.3)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(annual["year"], annual["speeding_tag_share_pct"], marker="o", linewidth=2.4, color="#28666e")
ax.set_title("Share of NYC police-reported crashes tagged ‘Unsafe Speed’, 2013–2025", loc="left", fontsize=14, weight="bold", pad=30)
ax.text(
    0, 1.02,
    "Percent of all crash records that year; a tag is present if any of five contributing-factor fields says Unsafe Speed. Missing/Unspecified factors stay in denominator; 2026 is partial and excluded.",
    transform=ax.transAxes, fontsize=8.5, color="#444444", va="bottom"
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Share of annual crash records (%)")
ax.set_xticks(annual["year"])
ax.tick_params(axis="x", rotation=45)
ax.set_xlim(2012.7, 2025.3)
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print(annual.to_string(index=False))
