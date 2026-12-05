from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
FACTORS = [f'"contributing_factor_vehicle_{i}"' for i in range(1, 6)]
alcohol_condition = " OR ".join(
    f"trim(cast({field} AS VARCHAR)) = 'Alcohol Involvement'" for field in FACTORS
)
data_literal = str(DATA).replace("'", "''")
con = duckdb.connect()
annual = con.execute(
    f"""
    SELECT year(crash_date)::INTEGER AS year,
           count(*)::BIGINT AS all_crash_rows,
           count(*) FILTER (WHERE {alcohol_condition})::BIGINT AS alcohol_recorded_crash_rows
    FROM read_parquet('{data_literal}')
    WHERE year(crash_date) BETWEEN 2013 AND 2025
    GROUP BY year ORDER BY year
    """
).fetchdf()
annual["alcohol_recorded_crash_share_pct"] = (
    annual["alcohol_recorded_crash_rows"] / annual["all_crash_rows"] * 100
)
annual.to_csv(OUT / "values_1.csv", index=False)
annual.to_csv(OUT / "values_2.csv", index=False)

limitation = (
    "Police-recorded factors only; factor 1 missing/unknown share fell from 58.6% (2013) "
    "to 21.8% (2017). Partial years 2012 and 2026 omitted."
)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(annual["year"], annual["alcohol_recorded_crash_rows"], marker="o", linewidth=2.2, color="#a53b28")
ax.set_title(
    "Annual count of crashes with recorded Alcohol Involvement\n"
    "All police-reported NYC crash rows, full years 2013–2025",
    fontsize=14,
    pad=20,
)
ax.text(0.5, 1.015, limitation, transform=ax.transAxes, ha="center", va="bottom", fontsize=8.5, color="#444444")
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash rows with recorded Alcohol Involvement")
ax.set_xticks(annual["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.tight_layout(rect=(0, 0, 1, 0.94))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(annual["year"], annual["alcohol_recorded_crash_share_pct"], marker="o", linewidth=2.2, color="#2b6e8a")
ax.set_title(
    "Annual share of all crashes with recorded Alcohol Involvement\n"
    "All police-reported NYC crash rows, full years 2013–2025",
    fontsize=14,
    pad=20,
)
ax.text(0.5, 1.015, limitation, transform=ax.transAxes, ha="center", va="bottom", fontsize=8.5, color="#444444")
ax.set_xlabel("Crash year")
ax.set_ylabel("Share of all crash rows (%)")
ax.set_xticks(annual["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.tight_layout(rect=(0, 0, 1, 0.94))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print(annual.to_string(index=False, formatters={"alcohol_recorded_crash_share_pct": "{:.4f}".format}))
