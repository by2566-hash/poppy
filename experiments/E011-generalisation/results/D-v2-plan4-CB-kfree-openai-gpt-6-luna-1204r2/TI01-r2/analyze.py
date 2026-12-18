import csv
import duckdb
import matplotlib.pyplot as plt
import pandas as pd

PARQUET = "./data/crashes.parquet"
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
NORMALIZED = {
    column: f"upper(trim(coalesce(cast({column} as varchar), '')))"
    for column in TYPE_COLUMNS
}
taxi_condition = " OR ".join(f"{NORMALIZED[c]} = 'TAXI'" for c in TYPE_COLUMNS)
private_labels = [
    "PASSENGER VEHICLE", "SEDAN", "4 DR SEDAN", "2 DR SEDAN",
    "SPORT UTILITY / STATION WAGON"
]
private_condition = " OR ".join(
    f"{NORMALIZED[c]} IN ({', '.join(repr(label) for label in private_labels)})"
    for c in TYPE_COLUMNS
)
query = f"""
WITH source AS (
  SELECT crash_date,
         number_of_persons_injured,
         number_of_persons_killed,
         ({taxi_condition}) AS has_taxi,
         ({private_condition}) AS has_private
  FROM read_parquet('{PARQUET}')
  WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
),
cohorts AS (
  SELECT crash_date, number_of_persons_injured, number_of_persons_killed,
         'Taxi-coded crash' AS vehicle_group
  FROM source
  WHERE has_taxi
    AND number_of_persons_injured IS NOT NULL
    AND number_of_persons_killed IS NOT NULL
  UNION ALL
  SELECT crash_date, number_of_persons_injured, number_of_persons_killed,
         'Private-car-coded crash' AS vehicle_group
  FROM source
  WHERE has_private
    AND number_of_persons_injured IS NOT NULL
    AND number_of_persons_killed IS NOT NULL
)
SELECT year(crash_date) AS year, vehicle_group,
       count(*) AS crash_records,
       count(*) FILTER (
         WHERE number_of_persons_injured + number_of_persons_killed > 0
       ) AS crashes_with_injury_or_death,
       sum(number_of_persons_injured + number_of_persons_killed) AS total_casualties
FROM cohorts
GROUP BY year, vehicle_group
ORDER BY year, vehicle_group
"""
data = duckdb.connect().execute(query).fetchdf()
data["year"] = data["year"].astype(int)

option1 = data.copy()
option1["percent_with_injury_or_death"] = (
    100 * option1["crashes_with_injury_or_death"] / option1["crash_records"]
)
option1.to_csv("./out/values_1.csv", index=False, float_format="%.6f")

option2 = data.copy()
option2["casualties_per_crash"] = option2["total_casualties"] / option2["crash_records"]
option2.to_csv("./out/values_2.csv", index=False, float_format="%.6f")

colors = {
    "Taxi-coded crash": "#d95f02",
    "Private-car-coded crash": "#1b6ca8",
}
labels = {
    "Taxi-coded crash": "Taxi-coded crashes",
    "Private-car-coded crash": "Private-car-coded crashes",
}

fig, ax = plt.subplots(figsize=(10.5, 5.6))
for group in colors:
    part = option1[option1.vehicle_group == group]
    ax.plot(
        part.year, part.percent_with_injury_or_death,
        marker="o", linewidth=2.2, markersize=4.5,
        color=colors[group], label=labels[group]
    )
ax.set_title(
    "Crashes with ≥1 person injured or killed\n"
    "Taxi- and private-car-coded crash records, NYC, 2013–2025",
    fontsize=14, loc="left", pad=16
)
ax.text(
    0, 1.02,
    "Crash-level share, not safety per trip; vehicle codes are exact-label proxies and outcomes cover all people in the crash.",
    transform=ax.transAxes, fontsize=9, color="#555555", va="bottom"
)
ax.set_ylabel("Crash records with injury or death (%)")
ax.set_xlabel("Crash year")
ax.set_xticks(range(2013, 2026, 1))
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.legend(frameon=False, loc="best")
fig.tight_layout()
fig.savefig("./out/option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10.5, 5.6))
for group in colors:
    part = option2[option2.vehicle_group == group]
    ax.plot(
        part.year, part.casualties_per_crash,
        marker="o", linewidth=2.2, markersize=4.5,
        color=colors[group], label=labels[group]
    )
ax.set_title(
    "Reported people injured or killed per crash\n"
    "Taxi- and private-car-coded crash records, NYC, 2013–2025",
    fontsize=14, loc="left", pad=16
)
ax.text(
    0, 1.02,
    "Crash-level burden, not safety per trip; vehicle codes are exact-label proxies and outcomes cover all people in the crash.",
    transform=ax.transAxes, fontsize=9, color="#555555", va="bottom"
)
ax.set_ylabel("Injured or killed persons per crash record")
ax.set_xlabel("Crash year")
ax.set_xticks(range(2013, 2026, 1))
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.legend(frameon=False, loc="best")
fig.tight_layout()
fig.savefig("./out/option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
