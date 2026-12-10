from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
matching = " OR ".join(f"{col} = 'Driver Inattention/Distraction'" for col in FACTORS)

con = duckdb.connect()
query = f"""
    SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
           COUNT(*)::BIGINT AS all_crashes,
           COUNT(*) FILTER (WHERE {matching})::BIGINT AS reported_distraction_crashes
    FROM read_parquet(?)
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY year
    ORDER BY year
"""
df = con.execute(query, [str(DATA)]).fetchdf()
con.close()
df["share_pct"] = df["reported_distraction_crashes"] / df["all_crashes"] * 100

for option_id in (1, 2):
    columns = ["year", "all_crashes", "reported_distraction_crashes"]
    if option_id == 2:
        columns.append("share_pct")
    df[columns].to_csv(OUT / f"values_{option_id}.csv", index=False, float_format="%.6f")

plt.rcParams.update({"font.size": 10, "axes.titlesize": 14, "axes.labelsize": 11})

fig, ax = plt.subplots(figsize=(10, 5.7), constrained_layout=True)
ax.bar(df["year"], df["reported_distraction_crashes"], color="#3E6B8A", width=0.78)
ax.set_title("Annual count of NYC police-reported crashes with Driver Inattention/Distraction\n(complete calendar years, 2013–2025)")
ax.set_xlabel("Crash year")
ax.set_ylabel("Crashes")
ax.set_xticks(df["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.01, -0.015, "One crash counted once if any of five vehicle-factor fields exactly matches. Only reported factors; 32.6% of rows have all five fields missing/unknown or coded 1/80.", ha="left", fontsize=8)
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.7), constrained_layout=True)
ax.plot(df["year"], df["share_pct"], color="#A64B3C", marker="o", linewidth=2)
ax.set_title("Share of NYC police-reported crashes with Driver Inattention/Distraction\n(complete calendar years, 2013–2025)")
ax.set_xlabel("Crash year")
ax.set_ylabel("Share of all crash rows (%)")
ax.set_xticks(df["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(alpha=0.25)
fig.text(0.01, -0.015, "Numerator: exact factor in any of five fields; denominator: all crash rows. Only reported factors; 32.6% of rows have all five fields missing/unknown or coded 1/80.", ha="left", fontsize=8)
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
