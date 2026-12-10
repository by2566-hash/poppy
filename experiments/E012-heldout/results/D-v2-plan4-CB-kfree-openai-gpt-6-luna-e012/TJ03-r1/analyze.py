from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
YEARS = list(range(2013, 2026))

con = duckdb.connect()
con.execute("SET threads=4")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{PARQUET.as_posix()}')")

# Option 1: person-death totals. SQL SUM ignores the 36 missing death fields;
# the values file separately carries annual crash counts for denominator context.
total = con.execute(
    """
    SELECT year(crash_date) AS year,
           sum(number_of_persons_killed) AS persons_killed,
           count(*) AS crash_rows,
           count(number_of_persons_killed) AS crashes_with_known_death_count
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year ORDER BY year
    """
).df()
total["year"] = total["year"].astype(int)
total.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.5))
ax.plot(total["year"], total["persons_killed"], marker="o", linewidth=2.3, color="#1f5a94")
ax.set_title("Recorded persons killed in NYC crashes, 2013–2025", loc="left", fontsize=14, weight="bold")
ax.set_ylabel("Persons killed (annual total)")
ax.set_xlabel("Crash year")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.01, 0.01, "NYC-only; 36 crash rows with missing death counts excluded. No other-city comparison is possible.", fontsize=9)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=170)
plt.close(fig)

# Option 2: normalize known recorded deaths by crash rows with known death counts.
rate = total.rename(columns={"persons_killed": "recorded_persons_killed"}).copy()
rate["deaths_per_1000_crashes"] = (
    rate["recorded_persons_killed"] / rate["crashes_with_known_death_count"] * 1000
)
rate.to_csv(OUT / "values_2.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.5))
ax.plot(rate["year"], rate["deaths_per_1000_crashes"], marker="o", linewidth=2.3, color="#a65324")
ax.set_title("Recorded deaths per 1,000 NYC crash rows, 2013–2025", loc="left", fontsize=14, weight="bold")
ax.set_ylabel("Persons killed per 1,000 crashes")
ax.set_xlabel("Crash year")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.01, 0.01, "NYC-only; denominator is reported crashes, not population or travel exposure. 36 rows with missing death counts excluded.", fontsize=9)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=170)
plt.close(fig)

# Option 3: deaths among the three road-user types for which the file supplies
# dedicated person-death columns. All three columns are complete in this period.
types = con.execute(
    """
    SELECT year(crash_date) AS year,
           sum(number_of_pedestrians_killed) AS pedestrians_killed,
           sum(number_of_cyclist_killed) AS cyclists_killed,
           sum(number_of_motorist_killed) AS motorists_killed
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year ORDER BY year
    """
).df()
types["year"] = types["year"].astype(int)
types.to_csv(OUT / "values_3.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.5))
for column, label, color in [
    ("pedestrians_killed", "Pedestrians", "#197a63"),
    ("cyclists_killed", "Cyclists", "#8b5aa6"),
    ("motorists_killed", "Motorists", "#d08b20"),
]:
    ax.plot(types["year"], types[column], marker="o", linewidth=2.1, label=label, color=color)
ax.set_title("Recorded deaths by road-user type in NYC crashes, 2013–2025", loc="left", fontsize=14, weight="bold")
ax.set_ylabel("Persons killed (annual total)")
ax.set_xlabel("Crash year")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.legend(frameon=False, ncol=3, loc="upper right")
fig.text(0.01, 0.01, "NYC-only; categories are pedestrians, cyclists, and motorists. No other-city comparison is possible.", fontsize=9)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(OUT / "option_3.png", dpi=170)
plt.close(fig)

con.close()
