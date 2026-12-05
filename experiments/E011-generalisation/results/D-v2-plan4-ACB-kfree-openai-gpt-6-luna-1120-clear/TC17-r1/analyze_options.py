from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent
data_path_sql = str(DATA).replace("'", "''")

con = duckdb.connect()
values = con.execute(
    f"""
    SELECT year(crash_date) AS year,
           CASE
             WHEN latitude IS NOT NULL AND longitude IS NOT NULL
               THEN 'Both latitude and longitude non-NULL'
             ELSE 'At least one coordinate NULL'
           END AS coordinate_status,
           count(*) AS crash_count
    FROM read_parquet('{data_path_sql}')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY year, coordinate_status
    ORDER BY year, coordinate_status
    """
).fetchdf()

years = list(range(2013, 2026))
statuses = [
    "Both latitude and longitude non-NULL",
    "At least one coordinate NULL",
]
wide = (
    values.pivot(index="year", columns="coordinate_status", values="crash_count")
    .reindex(index=years, columns=statuses)
    .fillna(0)
    .astype("int64")
)
values = (
    wide.rename_axis(index="year", columns="coordinate_status")
    .stack()
    .rename("crash_count")
    .reset_index()
)
annual_total = values.groupby("year")["crash_count"].transform("sum")
values["annual_total_crash_rows"] = annual_total.astype("int64")

limitation = (
    "NULL-based status only: non-NULL zero or out-of-range coordinates count as present; "
    "counts are not rates and annual row totals vary."
)
title = "Annual crash counts by coordinate NULL status\nNYC police-reported crashes, 2013–2025"

values.to_csv(OUT / "values_1.csv", index=False)
values.to_csv(OUT / "values_2.csv", index=False)

plot_values = wide
x = np.arange(len(years))
bar_width = 0.39
fig, ax = plt.subplots(figsize=(14, 7.5))
ax.bar(
    x - bar_width / 2,
    plot_values[statuses[0]],
    bar_width,
    label=statuses[0],
    color="#2474A6",
)
ax.bar(
    x + bar_width / 2,
    plot_values[statuses[1]],
    bar_width,
    label=statuses[1],
    color="#E58B3A",
)
ax.set_title(title, fontsize=15, pad=35)
fig.text(0.5, 0.92, limitation, ha="center", va="center", fontsize=9)
ax.set_xlabel("Crash year")
ax.set_ylabel("Number of crash rows")
ax.set_xticks(x, years)
ax.ticklabel_format(axis="y", style="plain")
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda val, _: f"{int(val):,}"))
ax.grid(axis="y", alpha=0.25)
ax.set_axisbelow(True)
ax.legend(loc="upper right", frameon=False)
fig.tight_layout(rect=[0, 0, 1, 0.9])
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(14, 7.5))
ax.bar(
    x,
    plot_values[statuses[0]],
    label=statuses[0],
    color="#2474A6",
)
ax.bar(
    x,
    plot_values[statuses[1]],
    bottom=plot_values[statuses[0]],
    label=statuses[1],
    color="#E58B3A",
)
ax.set_title(title, fontsize=15, pad=35)
fig.text(0.5, 0.92, limitation, ha="center", va="center", fontsize=9)
ax.set_xlabel("Crash year")
ax.set_ylabel("Number of crash rows")
ax.set_xticks(x, years)
ax.ticklabel_format(axis="y", style="plain")
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda val, _: f"{int(val):,}"))
ax.grid(axis="y", alpha=0.25)
ax.set_axisbelow(True)
ax.legend(loc="upper right", frameon=False)
fig.tight_layout(rect=[0, 0, 1, 0.9])
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
