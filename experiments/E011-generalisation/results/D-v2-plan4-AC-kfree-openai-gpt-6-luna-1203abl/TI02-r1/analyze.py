from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
START = "2013-01-01"
END = "2026-01-01"

con = duckdb.connect()
path = str(PARQUET).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{path}')")

borough_expr = """
CASE
  WHEN borough IS NULL OR trim(borough) = '' THEN '(missing)'
  WHEN upper(trim(borough)) = 'BRONX' THEN 'Bronx'
  WHEN upper(trim(borough)) = 'BROOKLYN' THEN 'Brooklyn'
  WHEN upper(trim(borough)) = 'MANHATTAN' THEN 'Manhattan'
  WHEN upper(trim(borough)) = 'QUEENS' THEN 'Queens'
  WHEN upper(trim(borough)) = 'STATEN ISLAND' THEN 'Staten Island'
  ELSE trim(borough)
END
"""
where = f"crash_date >= DATE '{START}' AND crash_date < DATE '{END}'"

pooled = con.execute(
    f"""
    SELECT {borough_expr} AS borough, count(*)::BIGINT AS crash_count
    FROM crashes
    WHERE {where}
    GROUP BY borough
    """
).df()
pooled["sort_order"] = pooled["borough"].map(
    {"Bronx": 1, "Brooklyn": 2, "Manhattan": 3, "Queens": 4, "Staten Island": 5, "(missing)": 6}
).fillna(7)
pooled = pooled.sort_values(["sort_order", "borough"]).drop(columns="sort_order").reset_index(drop=True)
pooled.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(9, 5.5))
colors = ["#7b8794" if borough == "(missing)" else "#2563a6" for borough in pooled["borough"]]
bars = ax.barh(pooled["borough"], pooled["crash_count"], color=colors)
ax.invert_yaxis()
ax.set_xlabel("Police-reported crashes (count)")
ax.set_ylabel("Borough")
ax.set_title("Police-reported crash counts by borough, 2013–2025", fontsize=14, pad=18)
fig.text(
    0.5,
    0.925,
    "All crashes dated 2013–2025; counts are not per-resident rates. Borough is missing for 30.9% of rows.",
    ha="center",
    fontsize=9,
    color="#444444",
)
ax.bar_label(bars, labels=[f"{int(value):,}" for value in pooled["crash_count"]], padding=4, fontsize=9)
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="x", alpha=0.2)
fig.tight_layout(rect=(0, 0, 1, 0.90))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

annual = con.execute(
    f"""
    SELECT year(crash_date)::INTEGER AS year,
           {borough_expr} AS borough,
           count(*)::BIGINT AS crash_count
    FROM crashes
    WHERE {where}
    GROUP BY year, borough
    ORDER BY year, borough
    """
).df()
years = list(range(2013, 2026))
boroughs = ["Bronx", "Brooklyn", "Manhattan", "Queens", "Staten Island", "(missing)"]
grid = pd.MultiIndex.from_product([years, boroughs], names=["year", "borough"]).to_frame(index=False)
annual = grid.merge(annual, on=["year", "borough"], how="left")
annual["crash_count"] = annual["crash_count"].fillna(0).astype("int64")
annual.to_csv(OUT / "values_2.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 6))
colors = {
    "Bronx": "#e07a2d",
    "Brooklyn": "#2563a6",
    "Manhattan": "#3a8f5b",
    "Queens": "#8a63ad",
    "Staten Island": "#c44e52",
    "(missing)": "#777777",
}
for borough in boroughs:
    values = annual[annual["borough"] == borough]
    ax.plot(
        values["year"],
        values["crash_count"],
        marker="o",
        linewidth=2,
        markersize=4,
        label=borough,
        color=colors[borough],
        linestyle="--" if borough == "(missing)" else "-",
    )
ax.set_title("Annual police-reported crash counts by borough, 2013–2025", fontsize=14, pad=18)
fig.text(
    0.5,
    0.925,
    "Full calendar years; counts are not per-resident rates. Borough is missing for 30.9% of rows.",
    ha="center",
    fontsize=9,
    color="#444444",
)
ax.set_xlabel("Calendar year")
ax.set_ylabel("Police-reported crashes (count)")
ax.set_xticks(years)
ax.tick_params(axis="x", rotation=45)
ax.grid(alpha=0.2)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(title="Borough", ncols=2, frameon=False)
fig.tight_layout(rect=(0, 0, 1, 0.90))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

con.close()
