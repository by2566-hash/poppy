import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
SOURCE = (ROOT / "data" / "crashes.parquet").as_posix().replace("'", "''")
alcohol_match = " OR ".join(
    f"contributing_factor_vehicle_{i} ILIKE '%alcohol%'" for i in range(1, 6)
)
con = duckdb.connect()
data = con.execute(
    f"""
    SELECT
      EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
      COUNT(*)::BIGINT AS all_reported_crashes,
      COUNT(*) FILTER (WHERE {alcohol_match})::BIGINT AS alcohol_tagged_crashes
    FROM read_parquet('{SOURCE}')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY year
    ORDER BY year
    """
).fetchdf()
data["alcohol_tagged_percent"] = (
    100 * data["alcohol_tagged_crashes"] / data["all_reported_crashes"]
)

for plan_id in (1, 2):
    with (OUT / f"values_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "year", "alcohol_tagged_crashes", "all_reported_crashes",
            "alcohol_tagged_percent",
        ])
        for row in data.itertuples(index=False):
            writer.writerow([
                int(row.year), int(row.alcohol_tagged_crashes),
                int(row.all_reported_crashes), f"{row.alcohol_tagged_percent:.6f}",
            ])

limitation = (
    "Alcohol is an explicit police-reported factor tag, not proof of causation; "
    "32.6% of rows have no usable coded factor in any of the five fields."
)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(data["year"], data["alcohol_tagged_crashes"], marker="o", linewidth=2.4, color="#176B87")
ax.set_title(
    "Annual count of NYC police-reported crashes tagged with alcohol\n"
    "All reported motor vehicle crash rows, complete calendar years 2013–2025",
    loc="left", fontsize=14, fontweight="bold", pad=16,
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Alcohol-tagged crash rows")
ax.set_xticks(data["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.01, 0.01, limitation, ha="left", fontsize=8.5, color="#444444")
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(data["year"], data["alcohol_tagged_percent"], marker="o", linewidth=2.4, color="#A34A28")
ax.set_title(
    "Annual share of NYC police-reported crashes tagged with alcohol\n"
    "Alcohol-tagged rows as a percentage of all reported motor vehicle crash rows, 2013–2025",
    loc="left", fontsize=14, fontweight="bold", pad=16,
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Alcohol-tagged crashes (% of all crashes)")
ax.set_xticks(data["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.01, 0.01, limitation, ha="left", fontsize=8.5, color="#444444")
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
