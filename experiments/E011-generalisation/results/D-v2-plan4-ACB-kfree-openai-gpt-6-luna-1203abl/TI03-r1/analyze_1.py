from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


DATA = Path("data/crashes.parquet")
VALUES = Path("out/values_1.csv")
CHART = Path("out/option_1.png")

con = duckdb.connect()
source = str(DATA).replace("'", "''")
values = con.execute(
    f"""SELECT year(crash_date) AS year, count(*) AS crash_rows
        FROM read_parquet('{source}')
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
        GROUP BY year ORDER BY year"""
).df()

expected_years = pd.DataFrame({"year": range(2013, 2026)})
values = expected_years.merge(values, on="year", how="left")
values["crash_rows"] = values["crash_rows"].fillna(0).astype("int64")
values.to_csv(VALUES, index=False)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(values["year"], values["crash_rows"], marker="o", linewidth=2, color="#176B87")
ax.set_title(
    "Annual count of crash rows — police-reported NYC motor vehicle crashes\n"
    "2013–2025",
    fontsize=13,
    pad=16,
)
ax.set_xlabel("Calendar year")
ax.set_ylabel("Crash records")
ax.set_xticks(values["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(
    0.5,
    0.015,
    "Limitation: no weather or traffic-exposure data; annual counts cannot estimate rainy-weather crash risk. "
    "Observed dates reach year boundaries, but source completeness is unverified.",
    ha="center",
    fontsize=8.5,
    wrap=True,
)
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(CHART, dpi=180, bbox_inches="tight")
plt.close(fig)
