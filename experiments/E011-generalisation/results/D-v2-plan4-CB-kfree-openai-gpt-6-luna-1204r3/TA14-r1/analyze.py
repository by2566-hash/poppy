import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
source = str(ROOT / "data" / "crashes.parquet")
con = duckdb.connect()
truck_conditions = " OR ".join(
    f"upper(trim(coalesce(vehicle_type_code{i}, ''))) LIKE '%TRUCK%'" for i in range(1, 6)
)
rows = con.execute(f"""
    SELECT year(crash_date) AS year,
           count(*) AS fatal_crashes,
           count(*) FILTER (WHERE {truck_conditions}) AS fatal_crashes_with_truck_code
    FROM read_parquet({source!r})
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
      AND number_of_persons_killed > 0
    GROUP BY year ORDER BY year
""").fetchall()

with (OUT / "values_1.csv").open("w", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["year", "fatal_crashes_with_truck_code"])
    writer.writerows((year, truck_count) for year, _, truck_count in rows)

with (OUT / "values_2.csv").open("w", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["year", "fatal_crashes_with_truck_code", "all_fatal_crashes", "truck_coded_share_percent"])
    writer.writerows((year, truck_count, fatal_count, 100 * truck_count / fatal_count)
                     for year, fatal_count, truck_count in rows)

years = [row[0] for row in rows]
truck_counts = [row[2] for row in rows]
shares = [100 * row[2] / row[1] for row in rows]

fig, ax = plt.subplots(figsize=(10, 5.5))
ax.plot(years, truck_counts, marker="o", linewidth=2, color="#245b8f")
ax.set_title("Annual count of fatal NYC crashes with a truck-coded vehicle", loc="left", weight="bold", pad=26)
ax.text(0, 1.015, "Fatal = at least one person killed; truck identified by TRUCK in any of five vehicle-type codes",
        transform=ax.transAxes, fontsize=9, color="#444444", va="bottom")
ax.set_xlabel("Crash year")
ax.set_ylabel("Fatal crashes with truck code")
ax.set_xticks(years)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.01, 0.01, "2013–2025 complete years only. Counts reflect explicit coding, not truck exposure or causal risk; 23,590 crashes have all five vehicle codes blank/unknown.",
         fontsize=8, color="#555555")
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.5))
ax.plot(years, shares, marker="o", linewidth=2, color="#9a5425")
ax.set_title("Share of fatal NYC crashes with a truck-coded vehicle", loc="left", weight="bold", pad=26)
ax.text(0, 1.015, "Numerator: truck-coded fatal crashes; denominator: all fatal crashes (at least one person killed)",
        transform=ax.transAxes, fontsize=9, color="#444444", va="bottom")
ax.set_xlabel("Crash year")
ax.set_ylabel("Share of fatal crashes (%)")
ax.set_xticks(years)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.01, 0.01, "2013–2025 complete years only. Not adjusted for truck exposure; 98 fatal crashes have all five vehicle codes blank/unknown and remain in the denominator.",
         fontsize=8, color="#555555")
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
