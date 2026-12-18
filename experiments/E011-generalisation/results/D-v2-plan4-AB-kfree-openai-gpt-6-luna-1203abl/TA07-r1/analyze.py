from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


OUT = Path("out")
con = duckdb.connect()
data = "data/crashes.parquet"

base = f"""
    SELECT year(crash_date) AS year,
           number_of_persons_injured,
           number_of_persons_killed
    FROM read_parquet('{data}')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
      AND dayofweek(crash_date) BETWEEN 1 AND 5
      AND ((crash_time >= TIME '07:00:00' AND crash_time < TIME '10:00:00')
        OR (crash_time >= TIME '16:00:00' AND crash_time < TIME '19:00:00'))
"""

annual = con.execute(f"""
    SELECT year,
           count(*) AS eligible_rows,
           count(*) FILTER (WHERE number_of_persons_injured IS NULL
                             OR number_of_persons_killed IS NULL) AS missing_harm_rows,
           count(*) FILTER (WHERE number_of_persons_injured IS NOT NULL
                             AND number_of_persons_killed IS NOT NULL)
             AS complete_harm_crash_records,
           sum(number_of_persons_injured) AS persons_injured,
           sum(number_of_persons_killed) AS persons_killed,
           count(*) FILTER (WHERE number_of_persons_injured > 0
                             OR number_of_persons_killed > 0)
             AS crashes_with_harm
    FROM ({base}) AS eligible
    GROUP BY year
    ORDER BY year
""").df()

annual["persons_injured_plus_killed"] = annual["persons_injured"] + annual["persons_killed"]
annual["harmed_persons_per_crash_record"] = (
    annual["persons_injured_plus_killed"] / annual["complete_harm_crash_records"]
)
annual["crashes_with_harm_share"] = (
    annual["crashes_with_harm"] / annual["complete_harm_crash_records"]
)

annual[[
    "year", "eligible_rows", "missing_harm_rows", "complete_harm_crash_records",
    "persons_injured", "persons_killed", "persons_injured_plus_killed",
    "harmed_persons_per_crash_record",
]].to_csv(OUT / "values_1.csv", index=False, float_format="%.8f")
annual[[
    "year", "eligible_rows", "missing_harm_rows", "complete_harm_crash_records",
    "crashes_with_harm", "crashes_with_harm_share",
]].to_csv(OUT / "values_2.csv", index=False, float_format="%.8f")

plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False,
                     "axes.spines.right": False})

fig, ax = plt.subplots(figsize=(10, 5.7), constrained_layout=True)
ax.plot(annual["year"], annual["harmed_persons_per_crash_record"],
        color="#a52824", marker="o", linewidth=2.5, markersize=5)
ax.set_title("Reported injured + killed people per weekday rush-hour crash\nNYC crash records, 2013–2025",
             loc="left", fontsize=15, fontweight="bold", pad=16)
ax.set_xlabel("Crash year")
ax.set_ylabel("Reported harmed persons per crash record")
ax.set_ylim(bottom=0)
ax.set_xticks(annual["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", color="#dddddd", linewidth=0.8)
ax.text(0, -0.23,
        "Weekdays, 7–10 a.m. or 4–7 p.m.; complete calendar years only.\n"
        "Crash records are not traffic exposure; does not measure risk per trip.",
        transform=ax.transAxes, fontsize=9, color="#444444", va="top")
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.7), constrained_layout=True)
ax.plot(annual["year"], annual["crashes_with_harm_share"] * 100,
        color="#205b8f", marker="o", linewidth=2.5, markersize=5)
ax.set_title("Share of weekday rush-hour crashes with reported injury or death\nNYC crash records, 2013–2025",
             loc="left", fontsize=15, fontweight="bold", pad=16)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash records with harm (%)")
ax.set_ylim(bottom=0)
ax.set_xticks(annual["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", color="#dddddd", linewidth=0.8)
ax.text(0, -0.23,
        "Weekdays, 7–10 a.m. or 4–7 p.m.; complete calendar years only.\n"
        "Crash records are not traffic exposure; does not measure risk per trip.",
        transform=ax.transAxes, fontsize=9, color="#444444", va="top")
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print(annual.to_string(index=False))
