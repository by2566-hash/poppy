import duckdb
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "crashes.parquet"
data_sql_path = str(DATA).replace("'", "''")
con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, number_of_persons_killed FROM read_parquet('{data_sql_path}')")

annual = con.execute("""
    SELECT year(crash_date) AS year,
           sum(number_of_persons_killed) AS persons_killed,
           count(*) AS crash_rows_with_known_killed
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
      AND number_of_persons_killed IS NOT NULL
    GROUP BY year(crash_date)
    ORDER BY year
""").df()
annual.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(annual["year"], annual["persons_killed"], marker="o", linewidth=2.2, color="#b33b32")
ax.set_title("Annual persons killed in police-reported motor vehicle crashes in NYC")
ax.set_xlabel("Crash year")
ax.set_ylabel("Persons reported killed")
ax.set_xticks(annual["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.01, 0.01, "NYC-only data; cannot compare with other large US cities. Excludes 36 crashes with missing killed counts.", fontsize=9)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=170)
plt.close(fig)

annual["deaths_per_1000_crashes"] = 1000 * annual["persons_killed"] / annual["crash_rows_with_known_killed"]
annual[["year", "persons_killed", "crash_rows_with_known_killed", "deaths_per_1000_crashes"]].to_csv(OUT / "values_2.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(annual["year"], annual["deaths_per_1000_crashes"], marker="o", linewidth=2.2, color="#225f8f")
ax.set_title("Annual deaths per 1,000 police-reported motor vehicle crashes in NYC")
ax.set_xlabel("Crash year")
ax.set_ylabel("Persons reported killed per 1,000 crash rows")
ax.set_xticks(annual["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.01, 0.01, "NYC-only data; cannot compare with other large US cities. Excludes 36 crashes with missing killed counts.", fontsize=9)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=170)
plt.close(fig)
