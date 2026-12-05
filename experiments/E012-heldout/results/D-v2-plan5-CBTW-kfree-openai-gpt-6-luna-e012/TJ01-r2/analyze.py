from pathlib import Path
import duckdb
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
PARQUET = str(ROOT / "data" / "crashes.parquet").replace("'", "''")
con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{PARQUET}')")

# Final plan 1: sum recorded pedestrian deaths across all crash rows in each year.
deaths = con.execute(
    """
    SELECT year(crash_date) AS year,
           count(*) AS crash_rows,
           sum(number_of_pedestrians_killed)::BIGINT AS pedestrians_killed
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year ORDER BY year
    """
).df()
deaths.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.6))
ax.plot(deaths["year"], deaths["pedestrians_killed"], marker="o", linewidth=2.4, color="#b23a48")
ax.set_title("Annual pedestrians recorded killed in NYC crashes\n(all crash rows dated 2013–2025)", fontsize=14, pad=14)
ax.set_xlabel("Crash year")
ax.set_ylabel("Pedestrians recorded killed (count)")
ax.set_xticks(deaths["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.5, 0.015, "Limitation: crash records have no pedestrian ages; counts are not age-specific risks or rates.", ha="center", fontsize=9)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

# Final plan 2: share of all valid crash rows in the year with at least one pedestrian death.
share = con.execute(
    """
    SELECT year(crash_date) AS year,
           count(*) FILTER (WHERE number_of_pedestrians_killed > 0)::BIGINT AS fatal_pedestrian_crash_rows,
           count(*)::BIGINT AS all_valid_crash_rows,
           100.0 * count(*) FILTER (WHERE number_of_pedestrians_killed > 0) / count(*) AS share_percent
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
      AND number_of_pedestrians_killed >= 0
    GROUP BY year ORDER BY year
    """
).df()
share.to_csv(OUT / "values_2.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.6))
ax.plot(share["year"], share["share_percent"], marker="o", linewidth=2.4, color="#2364aa")
ax.set_title("Share of NYC crash reports with ≥1 pedestrian recorded killed\n(all valid crash rows dated 2013–2025)", fontsize=14, pad=14)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash reports with pedestrian death (%)")
ax.set_xticks(share["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.5, 0.015, "Limitation: this is a share of crash reports, not pedestrian risk; ages and pedestrian exposure are unavailable.", ha="center", fontsize=9)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
con.close()
