from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"

con = duckdb.connect()
source = f"read_parquet('{DATA.as_posix()}')"
data = con.execute(
    f"""
    SELECT
        year(crash_date) AS year,
        count(*) AS crash_count,
        sum(number_of_persons_injured) AS persons_injured_reported_sum,
        sum(number_of_persons_killed) AS persons_killed_reported_sum
    FROM {source}
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY year(crash_date)
    ORDER BY year
    """
).df()
data["reported_injured_plus_killed"] = (
    data["persons_injured_reported_sum"] + data["persons_killed_reported_sum"]
)
data["reported_injured_killed_per_100_crashes"] = (
    100 * data["reported_injured_plus_killed"] / data["crash_count"]
)

values_1 = data[
    [
        "year",
        "crash_count",
        "persons_injured_reported_sum",
        "persons_killed_reported_sum",
        "reported_injured_plus_killed",
    ]
].copy()
values_1.to_csv(OUT / "values_1.csv", index=False)

values_2 = data[
    [
        "year",
        "crash_count",
        "reported_injured_plus_killed",
        "reported_injured_killed_per_100_crashes",
    ]
].copy()
values_2.to_csv(OUT / "values_2.csv", index=False)

plt.style.use("seaborn-v0_8-whitegrid")

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(
    values_1["year"],
    values_1["reported_injured_plus_killed"],
    color="#1f5a85",
    marker="o",
    linewidth=2.5,
)
ax.set_title(
    "Reported people injured or killed in NYC traffic crashes, 2013–2025",
    loc="left",
    fontsize=14,
    weight="bold",
    pad=22,
)
ax.text(
    0,
    1.025,
    "Annual sum across police-reported crashes; this is not a dollar-cost measure.",
    transform=ax.transAxes,
    fontsize=9,
    color="#444444",
)
ax.set_xlabel("Calendar year")
ax.set_ylabel("Reported injured + killed people")
ax.set_xticks(values_1["year"])
ax.tick_params(axis="x", rotation=45)
ax.margins(x=0.03)
fig.text(
    0.01,
    0.01,
    "All in-range crashes retained; injury counts are missing in 18 rows and death counts in 36 rows.",
    fontsize=8,
    color="#444444",
)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(
    values_2["year"],
    values_2["reported_injured_killed_per_100_crashes"],
    color="#a34a28",
    marker="o",
    linewidth=2.5,
)
ax.set_title(
    "Reported injured + killed people per 100 NYC traffic crashes, 2013–2025",
    loc="left",
    fontsize=14,
    weight="bold",
    pad=22,
)
ax.text(
    0,
    1.025,
    "Annual available injury and death counts divided by all crashes; not dollar cost.",
    transform=ax.transAxes,
    fontsize=9,
    color="#444444",
)
ax.set_xlabel("Calendar year")
ax.set_ylabel("Reported injured + killed per 100 crashes")
ax.set_xticks(values_2["year"])
ax.tick_params(axis="x", rotation=45)
ax.margins(x=0.03)
fig.text(
    0.01,
    0.01,
    "All crashes retained in denominator; outcome counts missing in 18 injury and 36 death rows.",
    fontsize=8,
    color="#444444",
)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
