import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = str(ROOT / "data" / "crashes.parquet").replace("'", "''")
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
speed_predicate = " OR ".join(
    f"lower(trim(coalesce({col}, ''))) = 'unsafe speed'" for col in FACTORS
)

con = duckdb.connect()
projection = ", ".join(["crash_date", *FACTORS, "number_of_persons_injured"])
con.execute(f"CREATE VIEW crashes AS SELECT {projection} FROM read_parquet('{DATA}')")
result = con.execute(
    f"""
    SELECT
      year(crash_date) AS year,
      count(*) AS all_crashes,
      count(*) FILTER (WHERE {speed_predicate}) AS speed_recorded_crashes,
      sum(number_of_persons_injured) FILTER (WHERE {speed_predicate}) AS reported_persons_injured
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY 1
    ORDER BY 1
    """
).fetchdf()
result["speed_recorded_share_percent"] = (
    result["speed_recorded_crashes"] / result["all_crashes"] * 100
)
result["reported_persons_injured"] = result["reported_persons_injured"].astype("int64")


def save_csv(path, columns):
    result[columns].to_csv(OUT / path, index=False, quoting=csv.QUOTE_MINIMAL)


years = result["year"].astype(int).tolist()

# Option 1: annual count of speed-recorded crash rows.
save_csv("values_1.csv", ["year", "speed_recorded_crashes"])
fig, ax = plt.subplots(figsize=(10, 5.5))
ax.plot(years, result["speed_recorded_crashes"], marker="o", color="#c4513b", linewidth=2.4)
ax.set_title("Annual count of NYC crashes with police-recorded Unsafe Speed", fontsize=15, pad=14)
ax.set_ylabel("Crash records per calendar year")
ax.set_xlabel("Crash year")
ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
ax.set_xticks(years)
ax.tick_params(axis="x", rotation=35)
ax.grid(axis="y", alpha=0.25)
fig.text(
    0.5,
    0.015,
    "Police-reported crashes; Unsafe Speed in any of five factor fields; 2013–2025. Unrecorded speeding is missed; partial 2026 omitted.",
    ha="center",
    fontsize=9,
)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180)
plt.close(fig)

# Option 2: speed-recorded crash share of all police-reported crashes.
save_csv(
    "values_2.csv",
    ["year", "all_crashes", "speed_recorded_crashes", "speed_recorded_share_percent"],
)
fig, ax = plt.subplots(figsize=(10, 5.5))
ax.plot(years, result["speed_recorded_share_percent"], marker="o", color="#3975a5", linewidth=2.4)
ax.set_title("Annual share of NYC police-reported crashes with Unsafe Speed recorded", fontsize=15, pad=14)
ax.set_ylabel("Speed-recorded crashes / all crashes (%)")
ax.set_xlabel("Crash year")
ax.set_xticks(years)
ax.tick_params(axis="x", rotation=35)
ax.grid(axis="y", alpha=0.25)
fig.text(
    0.5,
    0.015,
    "Denominator: all dated police-reported crashes. Factor 1 was Unspecified in 58.5% of 2013 records vs 25.7% in 2025; partial 2026 omitted.",
    ha="center",
    fontsize=9,
)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180)
plt.close(fig)

# Option 3: annual reported persons injured in speed-recorded crashes.
save_csv("values_3.csv", ["year", "speed_recorded_crashes", "reported_persons_injured"])
fig, ax = plt.subplots(figsize=(10, 5.5))
ax.plot(years, result["reported_persons_injured"], marker="o", color="#8a6a22", linewidth=2.4)
ax.set_title("Annual reported injuries in NYC crashes with Unsafe Speed recorded", fontsize=15, pad=14)
ax.set_ylabel("Reported persons injured in qualifying crashes")
ax.set_xlabel("Crash year")
ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
ax.set_xticks(years)
ax.tick_params(axis="x", rotation=35)
ax.grid(axis="y", alpha=0.25)
fig.text(
    0.5,
    0.015,
    "Person injuries summed across police-reported crashes with Unsafe Speed in any of five factor fields; coding does not establish cause. Partial 2026 omitted.",
    ha="center",
    fontsize=9,
)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_3.png", dpi=180)
plt.close(fig)
