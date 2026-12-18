from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


OUT = Path("out")
DATA = "data/crashes.parquet"
YEARS = list(range(2013, 2026))
BOROUGHS = ["Bronx", "Brooklyn", "Manhattan", "Queens", "Staten Island"]
MISSING_LABEL = "Borough missing/invalid"

con = duckdb.connect()
con.execute(
    f"""
    CREATE VIEW period AS
    SELECT
      CASE
        WHEN borough IS NULL OR trim(borough) = '' THEN '{MISSING_LABEL}'
        WHEN upper(trim(borough)) = 'BRONX' THEN 'Bronx'
        WHEN upper(trim(borough)) = 'BROOKLYN' THEN 'Brooklyn'
        WHEN upper(trim(borough)) = 'MANHATTAN' THEN 'Manhattan'
        WHEN upper(trim(borough)) = 'QUEENS' THEN 'Queens'
        WHEN upper(trim(borough)) = 'STATEN ISLAND' THEN 'Staten Island'
        ELSE '{MISSING_LABEL}'
      END AS borough_group,
      year(crash_date) AS year
    FROM read_parquet('{DATA}')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    """
)

# Framing 1: full-period count of crash rows.
counts = con.execute(
    """
    SELECT borough_group, count(*) AS crash_count
    FROM period
    GROUP BY borough_group
    ORDER BY crash_count DESC
    """
).df()
counts.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.8))
bars = ax.barh(counts["borough_group"], counts["crash_count"], color="#2878B5")
ax.invert_yaxis()
ax.set_xlabel("Police-reported crash records (count)")
ax.set_ylabel("")
fig.suptitle(
    "NYC police-reported crash count by recorded borough, 2013–2025",
    x=0.18,
    y=0.98,
    ha="left",
    fontsize=15,
    weight="bold",
)
fig.text(
    0.18,
    0.91,
    "Count of crash rows; not adjusted for borough population. 30.94% lack a usable borough and are shown separately.",
    fontsize=9,
    color="#555555",
    va="bottom",
)
ax.bar_label(bars, labels=[f"{int(x):,}" for x in counts["crash_count"]], padding=4, fontsize=9)
ax.spines[["top", "right", "left"]].set_visible(False)
ax.grid(axis="x", alpha=0.2)
ax.set_axisbelow(True)
fig.subplots_adjust(top=0.84)
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

# Framing 2: equally weighted mean of 13 calendar-year counts.
annual = con.execute(
    """
    SELECT borough_group, year, count(*) AS crash_count
    FROM period
    GROUP BY borough_group, year
    """
).df()
groups = BOROUGHS + [MISSING_LABEL]
grid = pd.MultiIndex.from_product([groups, YEARS], names=["borough_group", "year"])
annual = (
    annual.set_index(["borough_group", "year"])
    .reindex(grid, fill_value=0)
    .reset_index()
)
means = (
    annual.groupby("borough_group", as_index=False)
    .agg(mean_annual_crash_count=("crash_count", "mean"), total_crash_rows=("crash_count", "sum"))
)
means["years_in_mean"] = len(YEARS)
means = means.sort_values("mean_annual_crash_count", ascending=False)
means.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

fig, ax = plt.subplots(figsize=(10, 5.8))
bars = ax.barh(
    means["borough_group"],
    means["mean_annual_crash_count"],
    color="#4C956C",
)
ax.invert_yaxis()
ax.set_xlabel("Mean police-reported crash records per calendar year")
ax.set_ylabel("")
fig.suptitle(
    "Mean annual police-reported crash count by recorded borough, NYC, 2013–2025",
    x=0.18,
    y=0.98,
    ha="left",
    fontsize=15,
    weight="bold",
)
fig.text(
    0.18,
    0.91,
    "Annual counts averaged over 13 complete years; not adjusted for population. 30.94% lack usable borough.",
    fontsize=9,
    color="#555555",
    va="bottom",
)
ax.bar_label(
    bars,
    labels=[f"{x:,.0f}" for x in means["mean_annual_crash_count"]],
    padding=4,
    fontsize=9,
)
ax.spines[["top", "right", "left"]].set_visible(False)
ax.grid(axis="x", alpha=0.2)
ax.set_axisbelow(True)
fig.subplots_adjust(top=0.84)
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
