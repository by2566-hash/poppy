from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = (ROOT / "data" / "crashes.parquet").as_posix()
OUT = ROOT / "out"
factors = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
factor_match = " OR ".join(
    f"lower(trim(coalesce(CAST({name} AS VARCHAR), ''))) = 'pavement slippery'"
    for name in factors
)
con = duckdb.connect()
path_sql = DATA.replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{path_sql}')")
rows = con.execute(
    f"""SELECT year(crash_date) AS year,
               count(*) AS total_crash_records,
               count(*) FILTER (WHERE {factor_match}) AS pavement_slippery_factor_crash_records
        FROM crashes
        WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
        GROUP BY year ORDER BY year"""
).fetchdf()
years = pd.DataFrame({"year": range(2013, 2026)})
rows = years.merge(rows, how="left", on="year").fillna(0)
rows[["total_crash_records", "pavement_slippery_factor_crash_records"]] = rows[
    ["total_crash_records", "pavement_slippery_factor_crash_records"]
].astype("int64")
rows["share_percent"] = 100 * rows["pavement_slippery_factor_crash_records"] / rows["total_crash_records"]

count_values = rows[["year", "total_crash_records", "pavement_slippery_factor_crash_records"]]
count_values.to_csv(OUT / "values_1.csv", index=False)
share_values = rows[["year", "total_crash_records", "pavement_slippery_factor_crash_records", "share_percent"]]
share_values.to_csv(OUT / "values_2.csv", index=False)

fig, ax = plt.subplots(figsize=(11, 6))
ax.bar(rows["year"], rows["pavement_slippery_factor_crash_records"], color="#457b9d", width=0.76)
ax.set_title("Annual Count of NYC Crashes Reporting ‘Pavement Slippery’\nAll police-reported NYC crash records, 2013–2025", pad=15)
ax.set_xlabel("Calendar year")
ax.set_ylabel("Crash records with ≥1 matching factor")
ax.set_xticks(rows["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.5, 0.015, "Proxy only: this dataset records no rain/weather or traffic exposure; factor slots may be missing or unspecified.", ha="center", fontsize=9)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180)
plt.close(fig)

fig, ax = plt.subplots(figsize=(11, 6))
ax.plot(rows["year"], rows["share_percent"], color="#c05a3c", marker="o", linewidth=2.2)
ax.set_title("Annual Share of NYC Crashes Reporting ‘Pavement Slippery’\nAll police-reported NYC crash records in each year, 2013–2025", pad=15)
ax.set_xlabel("Calendar year")
ax.set_ylabel("Share of reported crash records (%)")
ax.set_xticks(rows["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.5, 0.015, "Proxy only: not rain-specific risk; denominator is crash reports, not rainy-hour, trip, or vehicle-mile exposure.", ha="center", fontsize=9)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180)
plt.close(fig)
