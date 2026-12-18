import csv
from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
SOURCE = "read_parquet(?)"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]


def load_check_rows():
    by_year = {}
    with (OUT / "check_1.csv").open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["fact"].startswith("population_rows_"):
                by_year[int(row["fact"].split("_")[-1])] = int(row["value"])
    return by_year


con = duckdb.connect()
query1 = f"""SELECT year(crash_date) AS year, count(*) AS crash_rows
            FROM {SOURCE}
            WHERE crash_date >= DATE '2013-01-01'
              AND crash_date < DATE '2026-01-01'
            GROUP BY year ORDER BY year"""
df1 = con.execute(query1, [str(DATA)]).df()
df1.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.6))
ax.plot(df1["year"], df1["crash_rows"], marker="o", linewidth=2, color="#245b8f")
ax.set_title("Police-reported crash rows per year in NYC (2013–2025)", pad=20)
ax.text(
    0.5,
    1.01,
    "Annual counts are not crash risk; the file has no rain or traffic-exposure data.",
    transform=ax.transAxes,
    ha="center",
    va="bottom",
    fontsize=9,
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Police-reported crash rows")
ax.set_xticks(df1["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

match = " OR ".join(
    f"lower(trim(coalesce({col}, ''))) = 'pavement slippery'" for col in FACTORS
)
query2 = f"""SELECT year(crash_date) AS year,
                   count(*) AS crash_rows,
                   count(*) FILTER (WHERE {match}) AS pavement_slippery_rows,
                   100.0 * count(*) FILTER (WHERE {match}) / count(*) AS percent_pavement_slippery
            FROM {SOURCE}
            WHERE crash_date >= DATE '2013-01-01'
              AND crash_date < DATE '2026-01-01'
            GROUP BY year ORDER BY year"""
df2 = con.execute(query2, [str(DATA)]).df()
df2.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

fig, ax = plt.subplots(figsize=(10, 5.6))
ax.plot(
    df2["year"],
    df2["percent_pavement_slippery"],
    marker="o",
    linewidth=2,
    color="#c15b24",
)
ax.set_title(
    "Share of NYC police-reported crashes with ‘Pavement Slippery’ recorded as a factor (2013–2025)",
    pad=20,
)
ax.text(
    0.5,
    1.01,
    "Share of all crash rows; this recorded factor is not a rain observation or a risk rate.",
    transform=ax.transAxes,
    ha="center",
    va="bottom",
    fontsize=9,
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Share of crash rows (%)")
ax.set_xticks(df2["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

# Verify the check-file population counts against the analysis denominators.
checked = load_check_rows()
for frame in (df1, df2):
    assert all(checked[int(row.year)] == int(row.crash_rows) for row in frame.itertuples())
