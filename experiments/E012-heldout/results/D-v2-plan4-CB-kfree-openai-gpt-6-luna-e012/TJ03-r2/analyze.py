from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
SOURCE = str(ROOT / "data" / "crashes.parquet")
YEARS = list(range(2013, 2026))

con = duckdb.connect()

# Option 1: annual count of known reported persons killed across NYC crashes.
total = con.execute(
    """
    SELECT year(crash_date) AS year,
           sum(number_of_persons_killed) AS reported_persons_killed
    FROM read_parquet(?)
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY year
    ORDER BY year
    """,
    [SOURCE],
).fetchdf()
total["year"] = total["year"].astype(int)
total = pd.DataFrame({"year": YEARS}).merge(total, on="year", how="left")
total["reported_persons_killed"] = total["reported_persons_killed"].astype("Int64")
total.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.5))
ax.plot(total["year"], total["reported_persons_killed"], marker="o", linewidth=2.2, color="#1769aa")
ax.set_title("Reported persons killed in NYC crashes, by year (2013–2025)", fontsize=14, pad=13)
ax.text(
    0.5,
    1.01,
    "NYC crash records only; annual counts are not exposure-adjusted and cannot compare cities",
    transform=ax.transAxes,
    ha="center",
    va="bottom",
    fontsize=9,
    color="#444444",
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Reported persons killed")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

# Option 2: annual counts for the three road-user death fields in the schema.
groups = {
    "Pedestrians": "number_of_pedestrians_killed",
    "Cyclists": "number_of_cyclist_killed",
    "Motorists": "number_of_motorist_killed",
}
selects = ",\n           ".join(f"sum({column}) AS \"{label}\"" for label, column in groups.items())
by_group = con.execute(
    f"""
    SELECT year(crash_date) AS year,
           {selects}
    FROM read_parquet(?)
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY year
    ORDER BY year
    """,
    [SOURCE],
).fetchdf()
by_group["year"] = by_group["year"].astype(int)
by_group = pd.DataFrame({"year": YEARS}).merge(by_group, on="year", how="left")
for label in groups:
    by_group[label] = by_group[label].astype("Int64")
by_group.to_csv(OUT / "values_2.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.5))
colors = {"Pedestrians": "#b23a48", "Cyclists": "#e09f3e", "Motorists": "#1769aa"}
for label in groups:
    ax.plot(by_group["year"], by_group[label], marker="o", linewidth=2, label=label, color=colors[label])
ax.set_title("Reported deaths in NYC crashes by recorded road-user group (2013–2025)", fontsize=14, pad=13)
ax.text(
    0.5,
    1.01,
    "NYC crash records only; annual counts are not exposure-adjusted and cannot compare cities",
    transform=ax.transAxes,
    ha="center",
    va="bottom",
    fontsize=9,
    color="#444444",
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Reported deaths")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.legend(frameon=False, ncol=3, loc="upper center")
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
