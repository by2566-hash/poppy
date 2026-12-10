import duckdb
import matplotlib.pyplot as plt
import pandas as pd

FACTOR_COLS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
ALCOHOL_TEST = " OR ".join(f"{c} = 'Alcohol Involvement'" for c in FACTOR_COLS)
query = f"""
SELECT
    year(crash_date) AS year,
    count(*) AS all_reported_crashes,
    sum(CASE WHEN {ALCOHOL_TEST} THEN 1 ELSE 0 END)::BIGINT AS alcohol_tagged_crashes
FROM read_parquet('data/crashes.parquet')
WHERE crash_date >= DATE '2013-01-01'
  AND crash_date < DATE '2026-01-01'
GROUP BY year
ORDER BY year
"""
values = duckdb.sql(query).df()
values["alcohol_tagged_share_pct"] = values["alcohol_tagged_crashes"] / values["all_reported_crashes"] * 100
values.to_csv("out/values_1.csv", index=False)
values.to_csv("out/values_2.csv", index=False)

plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})

fig, ax = plt.subplots(figsize=(10, 5.6))
ax.plot(values["year"], values["alcohol_tagged_crashes"], marker="o", linewidth=2.5, color="#a33d35")
ax.set_title("Annual number of NYC police-reported crashes tagged with alcohol involvement", fontsize=14, weight="bold", pad=24)
ax.text(0.0, 1.02, "At least one of five contributing-factor fields exactly says ‘Alcohol Involvement’; complete years 2013–2025",
        transform=ax.transAxes, fontsize=9.5, color="#444444")
ax.set_ylabel("Alcohol-tagged crash rows")
ax.set_xlabel("Crash year")
ax.set_xticks(values["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.01, 0.01, "Counts are police reports, not proof alcohol caused the crash. NULL/Unspecified factors may hide involvement; factor-1 recording completeness changes over time. Partial 2012 and 2026 excluded.", fontsize=8, color="#555555")
fig.tight_layout(rect=[0, 0.06, 1, 0.95])
fig.savefig("out/option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.6))
ax.plot(values["year"], values["alcohol_tagged_share_pct"], marker="o", linewidth=2.5, color="#386d8a")
ax.set_title("Share of NYC police-reported crashes tagged with alcohol involvement", fontsize=14, weight="bold", pad=24)
ax.text(0.0, 1.02, "Alcohol-tagged rows ÷ all crash rows; at least one of five fields exactly says ‘Alcohol Involvement’; 2013–2025",
        transform=ax.transAxes, fontsize=9.5, color="#444444")
ax.set_ylabel("Alcohol-tagged crashes (% of all crash rows)")
ax.set_xlabel("Crash year")
ax.set_xticks(values["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.01, 0.01, "Police-reported tags are not proof alcohol caused the crash. NULL/Unspecified factors may hide involvement; factor-1 recording completeness changes over time. Partial 2012 and 2026 excluded.", fontsize=8, color="#555555")
fig.tight_layout(rect=[0, 0.06, 1, 0.95])
fig.savefig("out/option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
