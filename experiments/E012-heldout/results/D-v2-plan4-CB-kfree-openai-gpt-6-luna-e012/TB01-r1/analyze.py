import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
YEARS_START = 2013
YEARS_END = 2025
vehicle_columns = [f"vehicle_type_code{i}" for i in range(1, 6)]
bus_test = " OR ".join(
    f"contains(upper(trim(coalesce({column}, ''))), 'BUS')" for column in vehicle_columns
)
data_sql = str(DATA).replace("'", "''")

con = duckdb.connect()
yearly = con.execute(
    f"""SELECT year(crash_date) AS year,
               count(*) AS total_crash_records,
               count(*) FILTER (WHERE {bus_test}) AS bus_crash_records
        FROM read_parquet('{data_sql}')
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
        GROUP BY year ORDER BY year"""
).df()
yearly["bus_crash_share"] = yearly["bus_crash_records"] / yearly["total_crash_records"]
yearly.to_csv(OUT / "values_1.csv", index=False, float_format="%.10f")
yearly.to_csv(OUT / "values_2.csv", index=False, float_format="%.10f")

# Option 1: annual absolute count.
fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(yearly["year"], yearly["bus_crash_records"], marker="o", linewidth=2.4, color="#156082")
ax.set_title(
    "Annual count of police-reported crashes with a BUS-labeled vehicle\n"
    "New York City · all crash records, complete calendar years 2013–2025",
    fontsize=13,
    pad=14,
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash records with at least one BUS-containing vehicle label")
ax.set_ylim(bottom=0)
ax.set_xticks(yearly["year"])
ax.tick_params(axis="x", labelrotation=45)
ax.grid(axis="y", color="#d9e1e5", linewidth=0.8)
ax.spines[["top", "right"]].set_visible(False)
fig.text(
    0.01,
    0.01,
    "Limitation: explicit BUS text in vehicle_type_code1–5 only; no bus-travel exposure denominator, and unknown labels can hide involvement.",
    ha="left",
    fontsize=8.5,
)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

# Option 2: share of all crash records in the same year.
fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(yearly["year"], yearly["bus_crash_share"] * 100, marker="o", linewidth=2.4, color="#a64b00")
ax.set_title(
    "Share of all police-reported crashes with a BUS-labeled vehicle\n"
    "New York City · all crash records, complete calendar years 2013–2025",
    fontsize=13,
    pad=14,
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Bus-labeled crash records (% of all crash records)")
ax.set_ylim(0, 4.3)
ax.set_xticks(yearly["year"])
ax.tick_params(axis="x", labelrotation=45)
ax.grid(axis="y", color="#d9e1e5", linewidth=0.8)
ax.spines[["top", "right"]].set_visible(False)
fig.text(
    0.01,
    0.01,
    "Limitation: a share of reported crashes, not bus crash risk; no bus-travel exposure denominator, and unknown labels remain in the denominator.",
    ha="left",
    fontsize=8.5,
)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
