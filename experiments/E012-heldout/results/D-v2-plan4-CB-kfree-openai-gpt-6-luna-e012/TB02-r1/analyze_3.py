from pathlib import Path

import duckdb
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
FACTOR_COLUMNS = ", ".join(f"contributing_factor_vehicle_{i}" for i in range(1, 6))
MATCH = " OR ".join(
    f"contributing_factor_vehicle_{i} = 'Aggressive Driving/Road Rage'" for i in range(1, 6)
)

con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, {FACTOR_COLUMNS} FROM read_parquet('{PARQUET}')")
values = con.execute(
    f"""SELECT year(crash_date)::INTEGER AS year,
               count(*) FILTER (WHERE {MATCH})::BIGINT AS crashes_with_any_road_rage_factor,
               count(*)::BIGINT AS all_crash_rows
        FROM crashes
        WHERE year(crash_date) BETWEEN 2013 AND 2025
        GROUP BY 1 ORDER BY 1"""
).df()
values.to_csv(OUT / "values_3.csv", index=False)

plt.style.use("seaborn-v0_8-whitegrid")
fig, ax = plt.subplots(figsize=(10.5, 6.2))
ax.plot(values["year"], values["crashes_with_any_road_rage_factor"], marker="o", linewidth=2.5, color="#6d5a91")
ax.set_title("Annual crashes with Aggressive Driving/Road Rage in any vehicle-factor field\nNYC police-reported crashes, complete years 2013–2025", loc="left", fontsize=14, weight="bold", pad=16)
ax.set_xlabel("Crash year")
ax.set_ylabel("Distinct crash records with exact label in any of five fields")
ax.set_xticks(values["year"])
ax.tick_params(axis="x", rotation=45)
ax.text(0, -0.24, "Limitation: vehicle-factor fields are often NULL or Unspecified, especially for later vehicle slots; only exact reported labels count. 2012 is partial and excluded.", transform=ax.transAxes, fontsize=9, color="#444444", va="top", wrap=True)
fig.subplots_adjust(bottom=0.27, top=0.84, left=0.12, right=0.97)
fig.savefig(OUT / "option_3.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print("Saved values_3.csv and option_3.png")
print(values.to_string(index=False))
