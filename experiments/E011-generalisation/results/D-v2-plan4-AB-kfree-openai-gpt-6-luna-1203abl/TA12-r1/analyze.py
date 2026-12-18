from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
YEARS = range(2013, 2026)

con = duckdb.connect()
annual = con.execute(
    """
    SELECT year(crash_date) AS year,
           count(*) AS eligible_crashes,
           sum(CASE WHEN number_of_persons_injured > 0
                         OR number_of_persons_killed > 0 THEN 1 ELSE 0 END)
               AS crashes_with_casualty,
           sum(number_of_persons_injured) AS reported_injured,
           sum(number_of_persons_killed) AS reported_killed
    FROM read_parquet(?)
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
      AND number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
    GROUP BY year
    ORDER BY year
    """,
    [str(DATA)],
).df()
con.close()

expected_years = list(YEARS)
if annual["year"].astype(int).tolist() != expected_years:
    raise ValueError("Analysis did not return each complete calendar year 2013-2025")

annual["casualty_crashes_pct"] = (
    annual["crashes_with_casualty"] / annual["eligible_crashes"] * 100
)
annual["total_reported_casualties"] = annual["reported_injured"] + annual["reported_killed"]
annual["mean_casualties_per_crash"] = (
    annual["total_reported_casualties"] / annual["eligible_crashes"]
)

plt.rcParams.update({"font.size": 10, "axes.titlesize": 14, "axes.labelsize": 11})

values_1 = annual[
    ["year", "eligible_crashes", "crashes_with_casualty", "casualty_crashes_pct"]
].copy()
values_1.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")
fig, ax = plt.subplots(figsize=(10.5, 5.8))
ax.plot(values_1["year"], values_1["casualty_crashes_pct"], marker="o", linewidth=2.2, color="#176B87")
ax.set_title("NYC crashes (2013–2025): share with ≥1 reported casualty", loc="left", pad=28)
ax.text(
    0,
    1.015,
    "Complete calendar years; police-reported crashes with both outcome counts present. Not a measure of crash force or exposure.",
    transform=ax.transAxes,
    fontsize=9,
    color="#555555",
    va="bottom",
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crashes with ≥1 person injured or killed (%)")
ax.set_xticks(expected_years)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

values_2 = annual[
    [
        "year",
        "eligible_crashes",
        "reported_injured",
        "reported_killed",
        "total_reported_casualties",
        "mean_casualties_per_crash",
    ]
].copy()
values_2.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")
fig, ax = plt.subplots(figsize=(10.5, 5.8))
ax.plot(values_2["year"], values_2["mean_casualties_per_crash"], marker="o", linewidth=2.2, color="#C0523A")
ax.set_title("NYC crashes (2013–2025): reported casualties per crash", loc="left", pad=28)
ax.text(
    0,
    1.015,
    "Complete calendar years; police-reported crashes with both outcome counts present. Not a measure of crash force or exposure.",
    transform=ax.transAxes,
    fontsize=9,
    color="#555555",
    va="bottom",
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Mean injured + killed people per crash")
ax.set_xticks(expected_years)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
