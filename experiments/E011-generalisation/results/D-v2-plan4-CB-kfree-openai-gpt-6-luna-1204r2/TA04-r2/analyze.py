import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
factor_values = ", ".join(FACTORS)
valid = [f"(NULLIF(lower(trim(coalesce({c}, ''))), '') NOT IN ('unspecified', 'unknown', 'not reported', 'not stated', 'n/a', 'na', 'none', 'null', 'not applicable'))" for c in FACTORS]
valid_expr = "(" + " OR ".join(valid) + ")"
distraction = [f"lower(trim(coalesce({c}, ''))) = 'driver inattention/distraction'" for c in FACTORS]
distraction_expr = "(" + " OR ".join(distraction) + ")"

con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, {factor_values} FROM read_parquet('{DATA.as_posix()}')")

# Confirm the literal factor label used by the final plans and retain its observed count for audit output.
label_query = " UNION ALL ".join(
    f"SELECT lower(trim({c})) AS factor, COUNT(*) AS n FROM crashes WHERE lower(trim(coalesce({c}, ''))) LIKE '%distraction%' GROUP BY 1"
    for c in FACTORS
)
labels = con.execute(f"SELECT factor, SUM(n) AS appearances FROM ({label_query}) GROUP BY factor ORDER BY appearances DESC").fetchdf()
if labels.empty or not (labels["factor"] == "driver inattention/distraction").any():
    raise RuntimeError(f"The planned factor label was not found; observed distraction labels: {labels.to_dict('records')}")

sql = f"""
    SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
           COUNT(*) AS all_crashes,
           COUNT(*) FILTER (WHERE {valid_expr}) AS known_factor_crashes,
           COUNT(*) FILTER (WHERE {distraction_expr}) AS distraction_tagged_crashes,
           COUNT(*) FILTER (WHERE {valid_expr} AND {distraction_expr}) AS distraction_tagged_known_factor_crashes
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year ORDER BY year
"""
df = con.execute(sql).fetchdf()
df["distraction_share_all_crashes_pct"] = 100 * df["distraction_tagged_crashes"] / df["all_crashes"]
df["distraction_share_known_factor_pct"] = 100 * df["distraction_tagged_known_factor_crashes"] / df["known_factor_crashes"]

count_values = df[["year", "distraction_tagged_crashes", "all_crashes", "distraction_share_all_crashes_pct"]].rename(
    columns={"distraction_tagged_crashes": "driver_inattention_distraction_crashes",
             "all_crashes": "all_police_reported_crashes",
             "distraction_share_all_crashes_pct": "share_of_all_crashes_pct"}
)
count_values.to_csv(OUT / "values_1.csv", index=False, float_format="%.5f")

share_values = df[["year", "distraction_tagged_known_factor_crashes", "known_factor_crashes", "distraction_share_known_factor_pct"]].rename(
    columns={"distraction_tagged_known_factor_crashes": "driver_inattention_distraction_crashes",
             "known_factor_crashes": "crashes_with_at_least_one_usable_factor",
             "distraction_share_known_factor_pct": "share_of_usable_factor_crashes_pct"}
)
share_values.to_csv(OUT / "values_2.csv", index=False, float_format="%.5f")

plt.style.use("seaborn-v0_8-whitegrid")
fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(df["year"], df["distraction_tagged_crashes"], marker="o", linewidth=2.2, color="#1769aa")
ax.set_title("Annual crashes with driver inattention/distraction recorded\nAll police-reported NYC crashes, complete years 2013–2025", loc="left", fontsize=14, weight="bold", pad=15)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash records tagged")
ax.set_xticks(df["year"])
ax.tick_params(axis="x", rotation=45)
ax.text(0, -0.24, "Police-recorded contributing factor, not actual distraction prevalence; partial endpoint years 2012 and 2026 are excluded.", transform=ax.transAxes, fontsize=9, color="#444")
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(df["year"], df["distraction_share_known_factor_pct"], marker="o", linewidth=2.2, color="#8e44ad")
ax.set_title("Share of crashes with a usable factor tagged for driver inattention/distraction\nCrashes with ≥1 usable contributing factor, complete years 2013–2025", loc="left", fontsize=14, weight="bold", pad=15)
ax.set_xlabel("Crash year")
ax.set_ylabel("Share of eligible crash records (%)")
ax.set_xticks(df["year"])
ax.tick_params(axis="x", rotation=45)
ax.text(0, -0.24, "Usable = ≥1 factor not missing, blank, or explicitly unknown/Unspecified; police records, not actual prevalence. Partial endpoint years are excluded.", transform=ax.transAxes, fontsize=9, color="#444")
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print("Distraction-related factor labels observed:")
print(labels.to_string(index=False))
print("Annual plotted values:")
print(df.to_string(index=False))
