from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


DATA = "data/crashes.parquet"
OUT = Path("out")

con = duckdb.connect()
values = con.execute(
    """
    SELECT
      CASE
        WHEN borough IS NULL OR trim(borough) = '' THEN 'Unknown'
        WHEN upper(trim(borough)) = 'BRONX' THEN 'Bronx'
        WHEN upper(trim(borough)) = 'BROOKLYN' THEN 'Brooklyn'
        WHEN upper(trim(borough)) = 'MANHATTAN' THEN 'Manhattan'
        WHEN upper(trim(borough)) = 'QUEENS' THEN 'Queens'
        WHEN upper(trim(borough)) = 'STATEN ISLAND' THEN 'Staten Island'
        ELSE trim(borough)
      END AS borough_group,
      count(*)::BIGINT AS crash_count
    FROM read_parquet(?)
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
      AND number_of_cyclist_injured >= 1
    GROUP BY borough_group
    """,
    [DATA],
).fetchdf()

order = ["Bronx", "Brooklyn", "Manhattan", "Queens", "Staten Island", "Unknown"]
values["borough_group"] = pd.Categorical(values["borough_group"], categories=order, ordered=True)
values = values.sort_values("borough_group").reset_index(drop=True)
values["borough_group"] = values["borough_group"].astype(str)
values.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.8))
bars = ax.barh(values["borough_group"], values["crash_count"], color="#2878A5")
ax.invert_yaxis()
ax.set_xlabel("Police-reported crash rows")
ax.set_ylabel("Borough")
ax.set_title("Crashes with at least one cyclist injured by borough, 2013–2025", loc="left", pad=30)
fig.text(
    0.125,
    0.91,
    "Full-period crash counts; 21.5% have missing/blank borough and are shown as Unknown. Not exposure-adjusted.",
    ha="left",
    va="center",
    fontsize=9,
    color="#444444",
)
ax.bar_label(bars, fmt="{:,.0f}", padding=5)
ax.set_xlim(0, max(values["crash_count"]) * 1.18)
ax.spines[["top", "right", "left"]].set_visible(False)
ax.grid(axis="x", color="#dddddd", linewidth=0.8)
ax.set_axisbelow(True)
fig.tight_layout(rect=(0, 0, 1, 0.9))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
