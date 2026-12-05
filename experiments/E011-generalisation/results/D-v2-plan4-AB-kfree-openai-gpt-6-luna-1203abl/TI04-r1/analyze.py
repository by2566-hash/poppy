from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
data_path = str(DATA).replace("'", "''")
con = duckdb.connect()
crashes = f"read_parquet('{data_path}')"

total = con.execute(
    f"""
    SELECT year(crash_date)::INTEGER AS year,
           count(*)::BIGINT AS crash_rows,
           sum(number_of_persons_killed)::BIGINT AS persons_killed
    FROM {crashes}
    WHERE crash_date >= DATE '2014-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year ORDER BY year
    """
).df()
years = pd.DataFrame({"year": range(2014, 2026)})
total = years.merge(total, on="year", how="left").fillna(0)
total[["year", "crash_rows", "persons_killed"]] = total[
    ["year", "crash_rows", "persons_killed"]
].astype("int64")
total.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(total["year"], total["persons_killed"], color="#1f5a94", marker="o", linewidth=2.2)
ax.set_title(
    "Recorded persons killed per year in NYC police-reported\n"
    "motor-vehicle crashes, 2014–2025",
    fontsize=14,
    pad=34,
)
ax.text(
    0.5,
    1.015,
    "Not a causal estimate of Vision Zero lives saved; 36 crash rows lack a death count; crash-row volume shifted sharply in 2020.",
    transform=ax.transAxes,
    ha="center",
    va="bottom",
    fontsize=9,
    color="#444444",
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Reported persons killed (annual sum)")
ax.set_xticks(total["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

categories = con.execute(
    f"""
    SELECT year(crash_date)::INTEGER AS year,
           count(*)::BIGINT AS crash_rows,
           sum(number_of_pedestrians_killed)::BIGINT AS pedestrian_deaths,
           sum(number_of_cyclist_killed)::BIGINT AS cyclist_deaths,
           sum(number_of_motorist_killed)::BIGINT AS motorist_deaths
    FROM {crashes}
    WHERE crash_date >= DATE '2014-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year ORDER BY year
    """
).df()
categories = years.merge(categories, on="year", how="left").fillna(0)
categories[[
    "year",
    "crash_rows",
    "pedestrian_deaths",
    "cyclist_deaths",
    "motorist_deaths",
]] = categories[[
    "year",
    "crash_rows",
    "pedestrian_deaths",
    "cyclist_deaths",
    "motorist_deaths",
]].astype("int64")
categories.to_csv(OUT / "values_2.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.8))
series = [
    ("pedestrian_deaths", "Pedestrians", "#b23b3b"),
    ("cyclist_deaths", "Cyclists", "#2c7a50"),
    ("motorist_deaths", "Motorists", "#3366a5"),
]
for column, label, color in series:
    ax.plot(categories["year"], categories[column], marker="o", linewidth=2, label=label, color=color)
ax.set_title(
    "Recorded pedestrian, cyclist, and motorist deaths per year in\n"
    "NYC police-reported motor-vehicle crashes, 2014–2025",
    fontsize=14,
    pad=34,
)
ax.text(
    0.5,
    1.015,
    "Available categories only; not a causal estimate of Vision Zero lives saved or exposure-adjusted; crash-row volume shifted sharply in 2020.",
    transform=ax.transAxes,
    ha="center",
    va="bottom",
    fontsize=9,
    color="#444444",
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Reported deaths (annual sum)")
ax.set_xticks(categories["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

con.close()
