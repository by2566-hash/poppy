from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


OUT = Path("out")
DATA = Path("data/crashes.parquet")

annual = duckdb.sql(
    """
    SELECT
        year(crash_date) AS year,
        count(*) AS denominator_crashes,
        sum(number_of_persons_injured + number_of_persons_killed) AS persons_harmed,
        sum(CASE WHEN number_of_persons_injured + number_of_persons_killed > 0
                 THEN 1 ELSE 0 END) AS crashes_with_harm
    FROM read_parquet(?)
    WHERE year(crash_date) BETWEEN 2013 AND 2025
      AND isodow(crash_date) BETWEEN 1 AND 5
      AND ((crash_time >= TIME '07:00:00' AND crash_time < TIME '10:00:00')
        OR (crash_time >= TIME '16:00:00' AND crash_time < TIME '19:00:00'))
      AND number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
    GROUP BY year(crash_date)
    ORDER BY year
    """,
    params=[str(DATA)],
).df()

annual["year"] = annual["year"].astype(int)
annual["mean_persons_harmed_per_crash"] = annual["persons_harmed"] / annual["denominator_crashes"]
annual["crashes_with_harm_pct"] = 100 * annual["crashes_with_harm"] / annual["denominator_crashes"]

option1 = annual[["year", "persons_harmed", "denominator_crashes", "mean_persons_harmed_per_crash"]].copy()
option1.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")

fig, ax = plt.subplots(figsize=(10.5, 5.8))
ax.plot(option1["year"], option1["mean_persons_harmed_per_crash"], color="#176b87", linewidth=2.8, marker="o", markersize=5)
ax.set_title("Mean persons injured or killed per reported weekday NYC rush-hour crash", loc="left", fontsize=15, weight="bold", pad=25)
ax.text(0, 1.015, "Weekdays, 7–10 a.m. or 4–7 p.m. · complete outcome records · complete calendar years 2013–2025",
        transform=ax.transAxes, fontsize=10.5, color="#444444")
ax.set_xlabel("Crash year")
ax.set_ylabel("Persons injured or killed per crash")
ax.set_xticks(option1["year"])
ax.tick_params(axis="x", labelrotation=45)
ax.grid(axis="y", color="#dddddd", linewidth=0.8)
ax.spines[["top", "right"]].set_visible(False)
fig.text(0.01, 0.015, "Police-reported crashes only; no traffic or trip exposure, so this is not exposure-adjusted risk. 2012 and partial 2026 excluded.", fontsize=8.5, color="#444444")
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

option2 = annual[["year", "crashes_with_harm", "denominator_crashes", "crashes_with_harm_pct"]].copy()
option2.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

fig, ax = plt.subplots(figsize=(10.5, 5.8))
ax.plot(option2["year"], option2["crashes_with_harm_pct"], color="#b24a32", linewidth=2.8, marker="o", markersize=5)
ax.set_title("Share of reported weekday NYC rush-hour crashes with injury or death", loc="left", fontsize=15, weight="bold", pad=25)
ax.text(0, 1.015, "Crashes with ≥1 person injured or killed · weekdays, 7–10 a.m. or 4–7 p.m. · complete outcome records · complete years 2013–2025",
        transform=ax.transAxes, fontsize=10.5, color="#444444")
ax.set_xlabel("Crash year")
ax.set_ylabel("Crashes involving injury or death (%)")
ax.set_xticks(option2["year"])
ax.tick_params(axis="x", labelrotation=45)
ax.grid(axis="y", color="#dddddd", linewidth=0.8)
ax.spines[["top", "right"]].set_visible(False)
fig.text(0.01, 0.015, "Police-reported crashes only; no traffic or trip exposure, so this is not exposure-adjusted risk. 2012 and partial 2026 excluded.", fontsize=8.5, color="#444444")
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
