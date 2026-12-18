from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
slots = [f"vehicle_type_code{i}" for i in range(1, 6)]
placeholders = "'unknown', 'unspecified', 'not reported', 'n/a', 'na', 'null', 'none', 'no data', '-'"

def usable(column):
    return (
        f"{column} IS NOT NULL AND TRIM({column}) <> '' "
        f"AND LOWER(TRIM({column})) NOT IN ({placeholders}) AND TRIM({column}) <> '0'"
    )

slot_count = " + ".join(f"CASE WHEN {usable(slot)} THEN 1 ELSE 0 END" for slot in slots)
conn = duckdb.connect()
conn.execute("SET threads=4")
conn.execute(
    f"""
    CREATE VIEW crashes AS
    SELECT crash_date, ({slot_count}) AS usable_vehicle_slots
    FROM '{DATA.as_posix()}'
    WHERE crash_date IS NOT NULL AND YEAR(crash_date) BETWEEN 2013 AND 2025
    """
)
annual = conn.execute(
    """
    SELECT YEAR(crash_date) AS year,
           COUNT(*) AS all_crash_reports,
           COUNT(*) FILTER (WHERE usable_vehicle_slots >= 1) AS eligible_reports,
           COUNT(*) FILTER (WHERE usable_vehicle_slots >= 2) AS proxy_multi_vehicle_reports
    FROM crashes
    GROUP BY YEAR(crash_date)
    ORDER BY year
    """
).df()
annual["share_percent"] = annual["proxy_multi_vehicle_reports"] / annual["eligible_reports"] * 100

values1 = annual[["year", "proxy_multi_vehicle_reports", "eligible_reports", "share_percent"]].copy()
values1.columns = ["year", "proxy_multi_vehicle_reports", "eligible_reports", "share_percent"]
values1.to_csv(OUT / "values_1.csv", index=False, float_format="%.4f")

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(annual["year"], annual["share_percent"], marker="o", linewidth=2, color="#235789")
ax.set_title("Share of eligible NYC crash reports with ≥2 recorded vehicle-type entries\n(complete calendar years 2013–2025)", fontsize=13, pad=14)
ax.set_xlabel("Crash year")
ax.set_ylabel("Share of reports (%)")
ax.set_ylim(0, 100)
ax.set_xticks(annual["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.5, 0.01, "Proxy based on five vehicle-type slots, not an authoritative vehicle count; partial endpoint years excluded.", ha="center", fontsize=8.5)
fig.tight_layout(rect=(0, 0.055, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

values2 = annual[["year", "proxy_multi_vehicle_reports", "all_crash_reports"]].copy()
values2.to_csv(OUT / "values_2.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(annual["year"], annual["proxy_multi_vehicle_reports"], marker="o", linewidth=2, color="#d1495b")
ax.set_title("Annual count of NYC crash reports with ≥2 recorded vehicle-type entries\n(all crash reports, complete calendar years 2013–2025)", fontsize=13, pad=14)
ax.set_xlabel("Crash year")
ax.set_ylabel("Qualifying crash reports")
ax.set_ylim(0, annual["proxy_multi_vehicle_reports"].max() * 1.1)
ax.set_xticks(annual["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.5, 0.01, "Proxy based on five vehicle-type slots, not an authoritative vehicle count; partial endpoint years excluded.", ha="center", fontsize=8.5)
fig.tight_layout(rect=(0, 0.055, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print(annual.to_string(index=False))
