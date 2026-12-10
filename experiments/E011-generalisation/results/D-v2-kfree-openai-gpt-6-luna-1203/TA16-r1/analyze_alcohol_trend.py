from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


BASE = Path(__file__).resolve().parent
DATA = BASE / "data" / "crashes.parquet"
OUT = BASE / "out"
OUT.mkdir(exist_ok=True)

alcohol_factor = " OR ".join(
    f"lower(coalesce(contributing_factor_vehicle_{i}, '')) = 'alcohol involvement'"
    for i in range(1, 6)
)
query = f"""
    SELECT
        year(crash_date) AS year,
        count(*) AS all_crashes,
        count(*) FILTER (WHERE {alcohol_factor}) AS alcohol_related_crashes
    FROM read_parquet('{DATA.as_posix()}')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY 1
    ORDER BY 1
"""
data = duckdb.connect().execute(query).df()
data["alcohol_share_pct"] = data["alcohol_related_crashes"] / data["all_crashes"] * 100

plt.rcParams.update({"font.size": 10, "axes.titlesize": 14, "axes.labelsize": 11})

# Framing 1: absolute number of crashes with alcohol recorded as a contributing factor.
count_data = data[["year", "alcohol_related_crashes"]]
count_data.to_csv(OUT / "values_1.csv", index=False)
fig, ax = plt.subplots(figsize=(9, 5.2))
ax.plot(count_data["year"], count_data["alcohol_related_crashes"], marker="o", color="#2563a6", linewidth=2)
ax.set_title("NYC crashes with alcohol recorded as a contributing factor")
ax.set_xlabel("Crash year")
ax.set_ylabel("Alcohol-related crashes (count)")
ax.set_xticks(count_data["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=160)
plt.close(fig)

# Framing 2: alcohol-attributed crashes as a share of all recorded crashes.
share_data = data[["year", "alcohol_share_pct"]]
share_data.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")
fig, ax = plt.subplots(figsize=(9, 5.2))
ax.plot(share_data["year"], share_data["alcohol_share_pct"], marker="o", color="#bd4b29", linewidth=2)
ax.set_title("Alcohol-attributed share of NYC crash records")
ax.set_xlabel("Crash year")
ax.set_ylabel("Alcohol-related crashes (% of all crashes)")
ax.set_xticks(share_data["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=160)
plt.close(fig)

print(data.to_string(index=False, formatters={"alcohol_share_pct": "{:.4f}".format}))
