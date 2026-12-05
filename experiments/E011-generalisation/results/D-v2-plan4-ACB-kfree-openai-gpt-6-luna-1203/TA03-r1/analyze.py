from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
factor_predicate = " OR ".join(
    f"lower(trim(coalesce(cast({col} AS VARCHAR), ''))) = 'unsafe speed'"
    for col in FACTORS
)
path_sql = str(DATA).replace("'", "''")
query = f"""
    SELECT year(crash_date)::INTEGER AS year,
           count(*)::BIGINT AS total_crashes,
           count(*) FILTER (WHERE {factor_predicate})::BIGINT AS unsafe_speed_crashes
    FROM read_parquet('{path_sql}')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY year
    ORDER BY year
"""
data = duckdb.connect().execute(query).df()
data["share_percent"] = 100 * data["unsafe_speed_crashes"] / data["total_crashes"]

# Framing 1: annual number of crash rows with the factor recorded.
data[["year", "unsafe_speed_crashes", "total_crashes"]].to_csv(
    OUT / "values_1.csv", index=False, float_format="%.6f"
)
fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(data["year"], data["unsafe_speed_crashes"], marker="o", linewidth=2.2, color="#b33b2e")
ax.set_title("Crashes with an Unsafe Speed factor recorded\nNYC police-reported crashes, 2013–2025", fontsize=14, pad=15)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash records")
ax.set_xticks(data["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.text(
    0.01, -0.23,
    "Recorded contributing-factor attribution, not speeding prevalence; all five factor fields are missing/unknown in 32.6% of included crashes.",
    transform=ax.transAxes, fontsize=9, va="top", wrap=True,
)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

# Framing 2: annual share of all crash rows with the factor recorded.
data[["year", "unsafe_speed_crashes", "total_crashes", "share_percent"]].to_csv(
    OUT / "values_2.csv", index=False, float_format="%.6f"
)
fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(data["year"], data["share_percent"], marker="o", linewidth=2.2, color="#235b8e")
ax.set_title("Share of crashes with an Unsafe Speed factor recorded\nAll NYC police-reported crashes, 2013–2025", fontsize=14, pad=15)
ax.set_xlabel("Crash year")
ax.set_ylabel("Share of crash records (%)")
ax.set_xticks(data["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.text(
    0.01, -0.23,
    "Denominator includes crashes with missing/unknown factor fields; this is recorded attribution, not speeding prevalence (all five fields are missing/unknown in 32.6%).",
    transform=ax.transAxes, fontsize=9, va="top", wrap=True,
)
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
