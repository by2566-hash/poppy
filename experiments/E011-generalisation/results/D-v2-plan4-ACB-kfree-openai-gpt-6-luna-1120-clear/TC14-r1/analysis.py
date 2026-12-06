from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "out"
parquet_path = str(BASE / "data" / "crashes.parquet").replace("'", "''")

con = duckdb.connect()
df = con.execute(f"""
    SELECT year(crash_date) AS year,
           count(*) AS all_crashes,
           count(*) FILTER (
               WHERE lower(trim(coalesce(contributing_factor_vehicle_1, ''))) = 'unspecified'
           ) AS unspecified_first_factor_crashes
    FROM read_parquet('{parquet_path}')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY year
    ORDER BY year
""").df()
df["percentage"] = 100 * df["unspecified_first_factor_crashes"] / df["all_crashes"]
df.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")

plt.figure(figsize=(10.5, 5.8))
plt.plot(df["year"], df["percentage"], marker="o", linewidth=2.2, color="#2667a8")
plt.xticks(df["year"], rotation=45)
plt.ylabel("Crashes with first-vehicle factor Unspecified (%)")
plt.xlabel("Crash year")
plt.ylim(0, 65)
plt.title("Share of all NYC police-reported crashes with first-vehicle factor ‘Unspecified’\n2013–2025")
plt.suptitle(
    "All crashes are in the denominator, including rows with missing or unrecognized factors; "
    "observed dates span each full calendar year.",
    fontsize=9,
    y=0.92,
)
plt.grid(axis="y", alpha=0.25)
plt.tight_layout(rect=(0, 0, 1, 0.89))
plt.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close()
