from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


OUT = Path("out")
PARQUET = "data/crashes.parquet"
YEARS = list(range(2013, 2026))
con = duckdb.connect()

crashes = con.execute(
    f"""
    SELECT year(crash_date)::INTEGER AS year, count(*)::BIGINT AS crash_rows
    FROM read_parquet('{PARQUET}')
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year ORDER BY year
    """
).df()
crashes = pd.DataFrame({"year": YEARS}).merge(crashes, on="year", how="left").fillna({"crash_rows": 0})
crashes["crash_rows"] = crashes["crash_rows"].astype("int64")
crashes.to_csv(OUT / "values_1.csv", index=False)

injuries = con.execute(
    f"""
    SELECT year(crash_date)::INTEGER AS year,
           sum(number_of_persons_injured)::BIGINT AS injured_persons_sum_nonmissing
    FROM read_parquet('{PARQUET}')
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
      AND number_of_persons_injured IS NOT NULL
    GROUP BY year ORDER BY year
    """
).df()
injuries = pd.DataFrame({"year": YEARS}).merge(injuries, on="year", how="left").fillna(
    {"injured_persons_sum_nonmissing": 0}
)
injuries["injured_persons_sum_nonmissing"] = injuries["injured_persons_sum_nonmissing"].astype("int64")
injuries.to_csv(OUT / "values_2.csv", index=False)
con.close()

plt.rcParams.update({"font.size": 10, "axes.titlesize": 14, "axes.labelsize": 11})

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(crashes["year"], crashes["crash_rows"], marker="o", linewidth=2.2, color="#176B87")
ax.set_title("Police-reported crash rows per year\nNYC crashes dated 2013–2025", loc="left", pad=14)
ax.set_xlabel("Calendar year of crash_date")
ax.set_ylabel("Number of crash rows")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.text(
    0,
    -0.25,
    "Limitation: no weather or traffic-exposure data; annual counts do not measure rain-related crash risk.",
    transform=ax.transAxes,
    ha="left",
    va="top",
    fontsize=9,
)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(
    injuries["year"],
    injuries["injured_persons_sum_nonmissing"],
    marker="o",
    linewidth=2.2,
    color="#B45136",
)
ax.set_title("Recorded injured-person total per year\nNYC police-reported crashes dated 2013–2025", loc="left", pad=14)
ax.set_xlabel("Calendar year of crash_date")
ax.set_ylabel("Sum of recorded persons injured")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.text(
    0,
    -0.25,
    "Sum excludes 18 crashes with missing injury counts. No weather or exposure data; this is not rain-related risk.",
    transform=ax.transAxes,
    ha="left",
    va="top",
    fontsize=9,
)
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
