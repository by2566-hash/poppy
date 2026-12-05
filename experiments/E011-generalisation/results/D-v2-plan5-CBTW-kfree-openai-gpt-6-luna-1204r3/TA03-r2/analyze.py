from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
speed_predicate = " OR ".join(
    f"upper(trim(coalesce(\"{col}\", ''))) = 'UNSAFE SPEED'" for col in FACTORS
)

con = duckdb.connect()
values = con.execute(
    f"SELECT year(crash_date) AS year, count(*) AS total_crash_rows, "
    f"count(*) FILTER (WHERE {speed_predicate}) AS unsafe_speed_crashes "
    "FROM read_parquet(?) "
    "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' "
    "GROUP BY year ORDER BY year",
    [str(PARQUET)],
).df()
values["share_percent"] = values["unsafe_speed_crashes"] / values["total_crash_rows"] * 100

assert values["year"].astype(int).tolist() == list(range(2013, 2026))
values[["year", "total_crash_rows", "unsafe_speed_crashes"]].to_csv(
    OUT / "values_1.csv", index=False
)
values[["year", "total_crash_rows", "unsafe_speed_crashes", "share_percent"]].to_csv(
    OUT / "values_2.csv", index=False, float_format="%.6f"
)

plt.rcParams.update({"font.size": 10, "axes.titlesize": 14, "axes.labelsize": 11})

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(values["year"], values["unsafe_speed_crashes"], marker="o", linewidth=2.2, color="#bb3e03")
ax.set_title("NYC police-reported crashes with Unsafe Speed recorded\n(one row per crash; 2013–2025)", pad=16)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash rows")
ax.set_xticks(values["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(
    0.5,
    0.015,
    "Limitation: recorded contributing factors are incomplete and changed sharply around 2016; this is not all speeding behavior or proof of causation.",
    ha="center",
    fontsize=8.5,
)
fig.tight_layout(rect=(0, 0.055, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(values["year"], values["share_percent"], marker="o", linewidth=2.2, color="#005f73")
ax.set_title("Share of NYC police-reported crashes with Unsafe Speed recorded\n(denominator: all crash rows; 2013–2025)", pad=16)
ax.set_xlabel("Crash year")
ax.set_ylabel("Share of crash rows (%)")
ax.set_xticks(values["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(
    0.5,
    0.015,
    "Limitation: factor recording changed sharply around 2016; missing/default factors remain in the denominator and do not qualify as Unsafe Speed.",
    ha="center",
    fontsize=8.5,
)
fig.tight_layout(rect=(0, 0.055, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print(values.to_string(index=False, formatters={"share_percent": "{:.3f}".format}))
