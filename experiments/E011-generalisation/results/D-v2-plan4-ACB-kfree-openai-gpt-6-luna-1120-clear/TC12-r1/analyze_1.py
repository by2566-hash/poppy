from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
DATA = str(ROOT / "data" / "crashes.parquet").replace("'", "''")

con = duckdb.connect()
annual = con.execute(f"""
    SELECT year(crash_date)::INTEGER AS year,
           count(*)::BIGINT AS all_crashes,
           count(*) FILTER (
               WHERE vehicle_type_code1 IS NULL OR trim(vehicle_type_code1) = ''
           )::BIGINT AS null_or_trimmed_blank
    FROM read_parquet('{DATA}')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY 1
    ORDER BY 1
""").df()
annual["percentage"] = annual["null_or_trimmed_blank"] / annual["all_crashes"] * 100
annual.to_csv(OUT / "values_1.csv", index=False, float_format="%.8f")

fig, ax = plt.subplots(figsize=(10, 5.8), constrained_layout=True)
ax.plot(annual["year"], annual["percentage"], marker="o", linewidth=2, color="#2463A6")
ax.set_xticks(annual["year"])
ax.tick_params(axis="x", rotation=45)
ax.set_ylabel("Crashes with NULL/blank vehicle_type_code1 (%)")
ax.set_xlabel("Crash year")
ax.grid(axis="y", alpha=0.3)
fig.suptitle(
    "Share of NYC police-reported crashes with vehicle_type_code1 NULL or blank\n"
    "All crash rows in each year, 2013–2025",
    fontsize=14,
)
ax.set_title(
    "Literal unknown markers remain in the denominator; date ranges do not establish complete reporting.",
    fontsize=9,
    pad=12,
)
fig.savefig(OUT / "option_1.png", dpi=180)
print(annual.to_string(index=False, formatters={"percentage": "{:.4f}%".format}))
print(f"Saved {OUT / 'option_1.png'} and {OUT / 'values_1.csv'}")
