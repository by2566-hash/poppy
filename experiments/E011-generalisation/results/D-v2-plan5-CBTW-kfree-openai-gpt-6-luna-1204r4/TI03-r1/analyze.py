from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
FACTOR_COLUMNS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
data_sql_path = str(DATA).replace("'", "''")
factor_match = " OR ".join(
    f"lower(trim(coalesce(\"{column}\", ''))) = 'pavement slippery'"
    for column in FACTOR_COLUMNS
)
con = duckdb.connect()
rows = con.execute(
    "SELECT year(crash_date) AS year, COUNT(*) AS all_crash_rows, "
    f"COUNT(*) FILTER (WHERE {factor_match}) AS pavement_slippery_crashes "
    f"FROM read_parquet('{data_sql_path}') "
    "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' "
    "GROUP BY year ORDER BY year"
).df()
rows["year"] = rows["year"].astype(int)
rows["share_pct"] = 100 * rows["pavement_slippery_crashes"] / rows["all_crash_rows"]
rows.to_csv(OUT / "values_1.csv", index=False)
rows.to_csv(OUT / "values_2.csv", index=False)

expected_years = list(range(2013, 2026))
if rows["year"].tolist() != expected_years:
    raise ValueError(f"Expected complete 2013-2025 year series; found {rows['year'].tolist()}")

plt.style.use("seaborn-v0_8-whitegrid")

fig, ax = plt.subplots(figsize=(10, 5.6))
ax.plot(rows["year"], rows["pavement_slippery_crashes"], color="#176B87", linewidth=2.4, marker="o", markersize=5)
ax.set_title("Annual count of NYC crashes reporting 'Pavement Slippery'\nPolice-reported motor vehicle crashes, 2013–2025", loc="left", fontsize=13, weight="bold", pad=17)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash rows")
ax.set_xticks(expected_years)
ax.tick_params(axis="x", rotation=45)
ax.set_ylim(bottom=0)
fig.text(0.11, 0.015, "Limitation: no rainfall or traffic-exposure data; slippery pavement is a reported factor, not proof of rain.", fontsize=9, color="#444444")
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.6))
ax.plot(rows["year"], rows["share_pct"], color="#B45F06", linewidth=2.4, marker="o", markersize=5)
ax.set_title("Annual share of NYC crash rows reporting 'Pavement Slippery'\nAll police-reported motor vehicle crash rows, 2013–2025", loc="left", fontsize=13, weight="bold", pad=17)
ax.set_xlabel("Crash year")
ax.set_ylabel("Share of crash rows (%)")
ax.set_xticks(expected_years)
ax.tick_params(axis="x", rotation=45)
ax.set_ylim(bottom=0)
fig.text(0.11, 0.015, "Limitation: this is not rainy-weather risk; rain and traffic exposure are absent, and factor reporting varies.", fontsize=9, color="#444444")
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print("Saved values_1.csv, values_2.csv, option_1.png, and option_2.png")
