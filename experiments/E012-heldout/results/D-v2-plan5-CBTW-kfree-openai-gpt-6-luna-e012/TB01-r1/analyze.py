from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]

con = duckdb.connect()
crashes = con.execute(
    "SELECT crash_date, " + ", ".join(TYPE_COLUMNS) + " FROM read_parquet(?)",
    [str(DATA)],
).fetchdf()
crashes = crashes[crashes["crash_date"].notna()].copy()
crashes["year"] = crashes["crash_date"].dt.year
crashes = crashes[crashes["year"].between(2013, 2025)].copy()
bus_slot = crashes[TYPE_COLUMNS].astype("string").apply(
    lambda col: col.str.contains("BUS", case=False, regex=False, na=False)
)
crashes["bus_involved"] = bus_slot.any(axis=1)
annual = crashes.groupby("year", sort=True).agg(
    total_crash_records=("crash_date", "size"),
    bus_crash_records=("bus_involved", "sum"),
).reset_index()
annual["share_bus_crashes"] = annual["bus_crash_records"] / annual["total_crash_records"]

count_values = annual[["year", "bus_crash_records", "total_crash_records"]].copy()
count_values.to_csv(OUT / "values_1.csv", index=False)
fig, ax = plt.subplots(figsize=(10, 5.6))
ax.plot(count_values["year"], count_values["bus_crash_records"], marker="o", linewidth=2.2, color="#1f5a85")
ax.set_title("Annual bus-involved police-reported crash records in NYC\nComplete calendar years, 2013–2025", loc="left", fontsize=14, weight="bold")
ax.set_xlabel("Calendar year")
ax.set_ylabel("Crash records with a BUS-labelled vehicle")
ax.set_xticks(count_values["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.01, 0.01, "Counts are not adjusted for bus trips, mileage, or fleet size; changing vehicle-type field availability may affect identification.", fontsize=9)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

share_values = annual[["year", "bus_crash_records", "total_crash_records", "share_bus_crashes"]].copy()
share_values["share_bus_crashes_pct"] = share_values["share_bus_crashes"] * 100
share_values.to_csv(OUT / "values_2.csv", index=False)
fig, ax = plt.subplots(figsize=(10, 5.6))
ax.plot(share_values["year"], share_values["share_bus_crashes_pct"], marker="o", linewidth=2.2, color="#a34e26")
ax.set_title("Share of NYC police-reported crash records involving a bus\nComplete calendar years, 2013–2025", loc="left", fontsize=14, weight="bold")
ax.set_xlabel("Calendar year")
ax.set_ylabel("Crash records with a BUS-labelled vehicle (%)")
ax.set_xticks(share_values["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.01, 0.01, "Share of all crash records, not a bus-exposure rate; changing vehicle-type field availability may affect identification.", fontsize=9)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
