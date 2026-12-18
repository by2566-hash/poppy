from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
data_path = str(DATA).replace("'", "''")
con = duckdb.connect()

# Final-plan population: full years 2013–2025, recorded rush-hour windows,
# and complete person-injury/person-death counts.
query = f"""
WITH selected AS (
    SELECT year(crash_date) AS year,
           number_of_persons_injured,
           number_of_persons_killed
    FROM read_parquet('{data_path}')
    WHERE year(crash_date) BETWEEN 2013 AND 2025
      AND ((hour(crash_time) BETWEEN 7 AND 9) OR (hour(crash_time) BETWEEN 16 AND 18))
      AND number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
)
SELECT year,
       count(*) AS eligible_crashes,
       count(*) FILTER (WHERE number_of_persons_injured > 0 OR number_of_persons_killed > 0)
           AS crashes_with_injury_or_death,
       sum(number_of_persons_injured) AS injured_people,
       sum(number_of_persons_killed) AS killed_people
FROM selected
GROUP BY year
ORDER BY year
"""
df = con.execute(query).df()
df["injury_or_death_crash_percent"] = 100 * df["crashes_with_injury_or_death"] / df["eligible_crashes"]
df["injured_plus_killed_people"] = df["injured_people"] + df["killed_people"]
df["mean_injured_plus_killed_people_per_crash"] = df["injured_plus_killed_people"] / df["eligible_crashes"]

expected_years = list(range(2013, 2026))
if df["year"].tolist() != expected_years:
    raise ValueError(f"Unexpected analysis years: {df['year'].tolist()}")

option1 = df[["year", "eligible_crashes", "crashes_with_injury_or_death", "injury_or_death_crash_percent"]].copy()
option1.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")
option2 = df[["year", "eligible_crashes", "injured_people", "killed_people", "injured_plus_killed_people", "mean_injured_plus_killed_people_per_crash"]].copy()
option2.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})

fig, ax = plt.subplots(figsize=(10, 6))
fig.subplots_adjust(left=0.10, right=0.98, top=0.78, bottom=0.18)
ax.plot(df["year"], df["injury_or_death_crash_percent"], color="#b63b32", marker="o", linewidth=2.8, markersize=6)
fig.suptitle("NYC rush-hour reported crashes with injury or death\nShare of crashes, 2013–2025", x=0.10, y=0.98, ha="left", fontsize=16, fontweight="bold")
fig.text(0.10, 0.855, "Rush hour: 07:00–09:59 and 16:00–18:59; excludes partial years and crashes with missing outcome counts. Not risk per trip or mile.", fontsize=9, color="#555555")
ax.set_xlabel("Calendar year")
ax.set_ylabel("Crashes with ≥1 injured or killed person (%)")
ax.set_xticks(expected_years)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", color="#dddddd", linewidth=0.8)
ax.set_axisbelow(True)
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 6))
fig.subplots_adjust(left=0.10, right=0.98, top=0.78, bottom=0.18)
ax.plot(df["year"], df["mean_injured_plus_killed_people_per_crash"], color="#205d78", marker="o", linewidth=2.8, markersize=6)
fig.suptitle("People injured or killed per NYC rush-hour reported crash\nAnnual mean, 2013–2025", x=0.10, y=0.98, ha="left", fontsize=16, fontweight="bold")
fig.text(0.10, 0.855, "Rush hour: 07:00–09:59 and 16:00–18:59; excludes partial years and crashes with missing outcome counts. Not risk per trip or mile.", fontsize=9, color="#555555")
ax.set_xlabel("Calendar year")
ax.set_ylabel("Injured + killed persons per crash")
ax.set_xticks(expected_years)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", color="#dddddd", linewidth=0.8)
ax.set_axisbelow(True)
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print(df.to_string(index=False))
