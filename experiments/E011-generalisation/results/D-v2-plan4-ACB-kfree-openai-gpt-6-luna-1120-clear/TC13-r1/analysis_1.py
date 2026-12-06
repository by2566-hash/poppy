import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


DATA = Path("data/crashes.parquet")
OUT = Path("out")
con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, contributing_factor_vehicle_1, number_of_persons_injured FROM read_parquet('{DATA.as_posix()}')")

rows = con.execute("""
    SELECT CASE
             WHEN number_of_persons_injured >= 1 THEN 'At least one person injured'
             WHEN number_of_persons_injured = 0 THEN 'Zero persons injured'
           END AS injury_status,
           count(*) AS crash_rows
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
      AND lower(trim(coalesce(contributing_factor_vehicle_1, ''))) = 'driver inattention/distraction'
      AND number_of_persons_injured IS NOT NULL
    GROUP BY 1
    ORDER BY CASE WHEN injury_status = 'At least one person injured' THEN 1 ELSE 2 END
""").fetchall()
values = {status: int(count) for status, count in rows}
order = ["At least one person injured", "Zero persons injured"]
values = {status: values.get(status, 0) for status in order}

with (OUT / "values_1.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["injury_status", "crash_rows"])
    writer.writerows((status, values[status]) for status in order)

fig, ax = plt.subplots(figsize=(9, 5.5))
bars = ax.bar(["At least one injured", "Zero injured"], [values[s] for s in order], color=["#2F6B8A", "#D49A42"], width=0.62)
ax.set_ylabel("Number of crash rows")
ax.set_title("Crashes by persons injured: absolute counts\nNYC police-reported crashes with first-vehicle factor Driver Inattention/Distraction, 2013–2025", pad=20)
ax.text(0.5, 1.005,
        "One of 443,203 factor-matching rows excluded for missing injury count; absolute counts depend on eligible crash volume.",
        transform=ax.transAxes, ha="center", va="bottom", fontsize=9, color="#444444")
ax.bar_label(bars, labels=[f"{values[s]:,}" for s in order], padding=4, fontsize=11)
ax.set_ylim(0, max(values.values()) * 1.14)
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", alpha=0.22)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)
