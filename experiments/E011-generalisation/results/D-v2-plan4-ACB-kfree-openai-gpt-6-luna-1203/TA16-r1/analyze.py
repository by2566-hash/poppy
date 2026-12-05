from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = str(ROOT / "data/crashes.parquet").replace("'", "''")

con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{PARQUET}')")
factors = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
matches = " OR ".join(f'"{column}" = \'Alcohol Involvement\'' for column in factors)
data = con.execute(
    f"""
    SELECT year(CAST(crash_date AS DATE)) AS year,
           count(*) FILTER (WHERE ({matches})) AS alcohol_recorded_crashes,
           count(*) AS all_crash_rows
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY 1
    ORDER BY 1
    """
).df()
data["year"] = data["year"].astype(int)
data["alcohol_recorded_crashes"] = data["alcohol_recorded_crashes"].astype(int)
data["all_crash_rows"] = data["all_crash_rows"].astype(int)
data["share_percent"] = data["alcohol_recorded_crashes"] / data["all_crash_rows"] * 100

if data["year"].tolist() != list(range(2013, 2026)):
    raise ValueError("Expected complete calendar years 2013-2025 per the final plans")

values_1 = data[["year", "alcohol_recorded_crashes", "all_crash_rows"]].copy()
values_1["metric_value"] = values_1["alcohol_recorded_crashes"]
values_1.to_csv(OUT / "values_1.csv", index=False)
values_2 = data[["year", "alcohol_recorded_crashes", "all_crash_rows", "share_percent"]].rename(
    columns={"share_percent": "metric_value_percent"}
)
values_2.to_csv(OUT / "values_2.csv", index=False)

limitation = "Recorded contributing-factor label only; missing or unspecified factors may leave alcohol involvement unrecorded."


def style_axis(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", color="#d9e0e7", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.set_xticks(data["year"])
    ax.tick_params(axis="x", rotation=45)


fig, ax = plt.subplots(figsize=(10.5, 6.3), constrained_layout=True)
ax.plot(data["year"], data["alcohol_recorded_crashes"], color="#9b3f32", linewidth=2.5, marker="o", markersize=5)
ax.set_title(
    "NYC crashes with alcohol recorded as a contributing factor\n"
    "Annual count of crash rows, complete calendar years 2013-2025",
    loc="left", fontsize=14, fontweight="bold", pad=18,
)
ax.set_ylabel("Crash rows with alcohol recorded")
ax.set_xlabel("Crash year")
style_axis(ax)
fig.text(0.01, -0.015, limitation, ha="left", va="top", fontsize=9, color="#4a5560")
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10.5, 6.3), constrained_layout=True)
ax.plot(data["year"], data["share_percent"], color="#285f78", linewidth=2.5, marker="o", markersize=5)
ax.set_title(
    "Share of NYC crash rows with alcohol recorded as a contributing factor\n"
    "Percent of all crash rows, complete calendar years 2013-2025",
    loc="left", fontsize=14, fontweight="bold", pad=18,
)
ax.set_ylabel("Share of all crash rows (%)")
ax.set_xlabel("Crash year")
style_axis(ax)
fig.text(0.01, -0.015, limitation, ha="left", va="top", fontsize=9, color="#4a5560")
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
