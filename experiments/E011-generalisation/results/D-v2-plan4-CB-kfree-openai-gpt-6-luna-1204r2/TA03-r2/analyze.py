import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
PARQUET = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
PREDICATE = " OR ".join(f"lower(trim({name})) = 'unsafe speed'" for name in FACTORS)

con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{PARQUET}')")
rows = con.execute(
    f"""
    SELECT year(crash_date) AS year,
           count(*) AS total_crashes,
           count(*) FILTER (WHERE {PREDICATE}) AS unsafe_speed_crashes
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY 1 ORDER BY 1
    """
).fetchall()

values = []
for year, total, speed in rows:
    values.append({
        "year": year,
        "total_crashes": total,
        "unsafe_speed_crashes": speed,
        "unsafe_speed_share": speed / total,
        "unsafe_speed_share_percent": speed / total * 100,
    })

with (OUT / "values_1.csv").open("w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=["year", "unsafe_speed_crashes", "total_crashes"])
    writer.writeheader()
    for item in values:
        writer.writerow({key: item[key] for key in writer.fieldnames})

with (OUT / "values_2.csv").open("w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=["year", "unsafe_speed_share", "unsafe_speed_share_percent", "unsafe_speed_crashes", "total_crashes"])
    writer.writeheader()
    for item in values:
        writer.writerow(item)

plt.figure(figsize=(10, 5.8))
plt.plot([r["year"] for r in values], [r["unsafe_speed_crashes"] for r in values], marker="o", linewidth=2, color="#b23a48")
plt.title("NYC crashes listing Unsafe Speed, 2013–2025\nPolice-reported motor vehicle crashes; full calendar years")
plt.xlabel("Crash year")
plt.ylabel("Crashes with Unsafe Speed listed")
plt.xticks([r["year"] for r in values], rotation=45)
plt.grid(axis="y", alpha=0.25)
plt.figtext(0.01, 0.01, "Limitation: contributing factors are reported labels, not a direct measure of speeding; missing/unspecified factors may hide cases.", ha="left", fontsize=8)
plt.tight_layout(rect=(0, 0.06, 1, 1))
plt.savefig(OUT / "option_1.png", dpi=180)
plt.close()

plt.figure(figsize=(10, 5.8))
plt.plot([r["year"] for r in values], [r["unsafe_speed_share_percent"] for r in values], marker="o", linewidth=2, color="#2a6f97")
plt.title("Share of NYC crashes listing Unsafe Speed, 2013–2025\nAmong all police-reported motor vehicle crashes; full calendar years")
plt.xlabel("Crash year")
plt.ylabel("Crashes listing Unsafe Speed (%)")
plt.xticks([r["year"] for r in values], rotation=45)
plt.grid(axis="y", alpha=0.25)
plt.figtext(0.01, 0.01, "Limitation: contributing factors are reported labels, not a direct measure of speeding; missing/unspecified factors may hide cases.", ha="left", fontsize=8)
plt.tight_layout(rect=(0, 0.06, 1, 1))
plt.savefig(OUT / "option_2.png", dpi=180)
plt.close()
