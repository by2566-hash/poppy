from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "crashes.parquet"

factor_match = " OR ".join(
    f"regexp_matches(lower(coalesce(CAST(contributing_factor_vehicle_{i} AS VARCHAR), '')), 'alcohol')"
    for i in range(1, 6)
)
con = duckdb.connect()
yearly = con.execute(
    f"""SELECT YEAR(crash_date) AS year,
                  COUNT(*) AS total_crashes,
                  COUNT(*) FILTER (WHERE {factor_match}) AS alcohol_factor_crashes
           FROM read_parquet('{DATA}')
           WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
           GROUP BY year ORDER BY year"""
).df()
yearly["share_pct"] = yearly["alcohol_factor_crashes"] / yearly["total_crashes"] * 100

assert yearly["year"].tolist() == list(range(2013, 2026))
assert int(yearly["total_crashes"].sum()) == 2_132_218

values = yearly[["year", "total_crashes", "alcohol_factor_crashes", "share_pct"]].copy()
for option_id in (1, 2):
    values.to_csv(OUT / f"values_{option_id}.csv", index=False, float_format="%.6f")

plt.rcParams.update({"font.size": 10, "axes.titlesize": 13, "axes.labelsize": 10})

fig, ax = plt.subplots(figsize=(10, 5.7))
ax.plot(yearly["year"], yearly["alcohol_factor_crashes"], marker="o", linewidth=2.2, color="#176B87")
ax.set_title("Annual count with an explicit alcohol-factor mention\nNYC police-reported crashes, complete years 2013–2025", pad=14)
ax.text(
    0.5, 1.01,
    "Only explicit contributing-factor text is counted; missing/'Unspecified' factors may hide involvement.",
    transform=ax.transAxes, ha="center", va="bottom", fontsize=8.5, color="#555555",
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash records")
ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:,.0f}"))
ax.set_xticks(yearly["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.7))
ax.plot(yearly["year"], yearly["share_pct"], marker="o", linewidth=2.2, color="#A34A28")
ax.set_title("Share of annual crash records with an explicit alcohol-factor mention\nNYC police-reported crashes, complete years 2013–2025", pad=14)
ax.text(
    0.5, 1.01,
    "All crash records remain in each year's denominator; missing/'Unspecified' factors may hide involvement.",
    transform=ax.transAxes, ha="center", va="bottom", fontsize=8.5, color="#555555",
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash records with explicit alcohol factor (%)")
ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.2f}%"))
ax.set_xticks(yearly["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print(yearly.to_string(index=False, formatters={"share_pct": "{:.4f}".format}))
