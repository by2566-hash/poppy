from pathlib import Path
import json

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
YEARS = range(2013, 2026)
truck_expr = " OR ".join(
    f"upper(trim(coalesce(vehicle_type_code{i}, ''))) LIKE '%TRUCK%'"
    for i in range(1, 6)
)
path = str(DATA).replace("'", "''")
con = duckdb.connect()
data = con.execute(
    f"""SELECT year(crash_date) AS year,
               count(*) AS all_crash_rows,
               count(*) FILTER (WHERE number_of_persons_killed > 0) AS fatal_crash_rows,
               count(*) FILTER (
                   WHERE number_of_persons_killed > 0 AND ({truck_expr})
               ) AS truck_fatal_crash_rows
        FROM read_parquet('{path}')
        WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
        GROUP BY year ORDER BY year"""
).fetchdf()
con.close()

expected = list(YEARS)
if data["year"].astype(int).tolist() != expected:
    raise ValueError(f"Unexpected years in analysis: {data['year'].tolist()}")
data["year"] = data["year"].astype(int)
data["truck_share_of_fatal_crashes_pct"] = (
    100 * data["truck_fatal_crash_rows"] / data["fatal_crash_rows"]
)
data.to_csv(OUT / "values_1.csv", index=False)
data.to_csv(OUT / "values_2.csv", index=False)

plt.rcParams.update({"font.size": 10, "axes.titlesize": 15, "axes.labelsize": 11})

fig, ax = plt.subplots(figsize=(11, 6))
ax.bar(data["year"], data["truck_fatal_crash_rows"], color="#315a7d", width=0.72)
ax.set_title("Annual fatal crash records involving a truck-coded vehicle\nNYC police-reported crashes, complete years 2013–2025", loc="left", pad=22)
ax.text(
    0, 1.015,
    "Truck = any vehicle type code containing ‘TRUCK’; coding/completeness changed over time; not exposure-adjusted.",
    transform=ax.transAxes, fontsize=9, color="#555555", va="bottom",
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Fatal crash records with a truck code")
ax.set_xticks(data["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.tight_layout(rect=[0, 0, 1, 0.92])
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(11, 6))
ax.plot(
    data["year"], data["truck_share_of_fatal_crashes_pct"],
    color="#a43b46", marker="o", linewidth=2.4,
)
ax.set_title("Share of fatal crash records involving a truck-coded vehicle\nNYC police-reported crashes, complete years 2013–2025", loc="left", pad=22)
ax.text(
    0, 1.015,
    "Denominator: fatal crash records; truck = any vehicle type code containing ‘TRUCK’; coding/completeness changed over time.",
    transform=ax.transAxes, fontsize=9, color="#555555", va="bottom",
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Truck-coded share of fatal crash records (%)")
ax.set_xticks(data["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(alpha=0.25)
fig.tight_layout(rect=[0, 0, 1, 0.92])
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
