from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
source = str(ROOT / "data" / "crashes.parquet").replace("'", "''")
con = duckdb.connect()
values = con.execute(
    f"SELECT year(crash_date) AS year, count(*) AS crash_records "
    f"FROM read_parquet('{source}') "
    "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' "
    "GROUP BY year ORDER BY year"
).df()
values["year"] = values["year"].astype(int)
values.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.6))
ax.plot(values["year"], values["crash_records"], marker="o", linewidth=2.2, color="#176B87")
ax.set_title("Annual count of police-reported NYC motor vehicle crash records\n2013–2025", pad=15)
ax.set_xlabel("Calendar year of crash_date")
ax.set_ylabel("Crash records (count)")
ax.set_xticks(values["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.text(
    0.01,
    -0.25,
    "Limitation: no rain/weather observations or exposure denominator; counts cannot estimate rainy-weather crash risk.",
    transform=ax.transAxes,
    ha="left",
    va="top",
    fontsize=9,
    wrap=True,
)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
