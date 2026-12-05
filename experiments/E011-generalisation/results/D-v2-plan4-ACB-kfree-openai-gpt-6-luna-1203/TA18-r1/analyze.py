from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


OUT = Path("out")
con = duckdb.connect()
con.execute("""
    CREATE VIEW eligible_manhattan AS
    SELECT
        YEAR(crash_date) AS year,
        number_of_persons_killed
    FROM read_parquet('data/crashes.parquet')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
      AND UPPER(TRIM(borough)) = 'MANHATTAN'
      AND number_of_persons_killed IS NOT NULL
""")

option_1 = con.execute("""
    SELECT
        year,
        COUNT(*) AS eligible_crash_rows,
        SUM(number_of_persons_killed) AS recorded_persons_killed,
        100.0 * SUM(number_of_persons_killed) / COUNT(*) AS persons_killed_per_100_crashes
    FROM eligible_manhattan
    GROUP BY year
    ORDER BY year
""").df()
option_1.to_csv(OUT / "values_1.csv", index=False)

option_2 = con.execute("""
    SELECT
        year,
        COUNT(*) AS eligible_crash_rows,
        COUNT(*) FILTER (WHERE number_of_persons_killed > 0) AS crashes_with_person_killed,
        100.0 * COUNT(*) FILTER (WHERE number_of_persons_killed > 0) / COUNT(*) AS fatal_crash_share_pct
    FROM eligible_manhattan
    WHERE number_of_persons_killed >= 0
    GROUP BY year
    ORDER BY year
""").df()
option_2.to_csv(OUT / "values_2.csv", index=False)

limitation = (
    "2013–2025; borough-missing/unknown records cannot be assigned to Manhattan, "
    "and Manhattan records missing the fatality field are excluded. "
    "Crash-record measures, not exposure-adjusted risk."
)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(option_1["year"], option_1["persons_killed_per_100_crashes"], marker="o", linewidth=2.2, color="#b23a48")
ax.set_title("Recorded persons killed per 100 Manhattan crash records\nPolice-reported crashes, calendar years 2013–2025", loc="left", fontsize=14, pad=14)
ax.set_xlabel("Crash year")
ax.set_ylabel("Persons killed per 100 eligible crash records")
ax.set_xticks(option_1["year"])
ax.tick_params(axis="x", labelrotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.12, 0.015, limitation, ha="left", va="bottom", fontsize=8.5, wrap=True)
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(option_2["year"], option_2["fatal_crash_share_pct"], marker="o", linewidth=2.2, color="#2a6f97")
ax.set_title("Manhattan crash records with one or more persons killed\nShare of police-reported crashes, calendar years 2013–2025", loc="left", fontsize=14, pad=14)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash records with ≥1 person killed (%)")
ax.set_xticks(option_2["year"])
ax.tick_params(axis="x", labelrotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.12, 0.015, limitation, ha="left", va="bottom", fontsize=8.5, wrap=True)
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
