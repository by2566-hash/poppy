from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
factor_cols = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
is_alcohol = " OR ".join(
    f"coalesce({col} = 'Alcohol Involvement', false)" for col in factor_cols
)
con = duckdb.connect()
table = f"read_parquet('{DATA.as_posix()}')"
values = con.execute(
    f"SELECT year(crash_date) AS year, count(*) AS total_crash_rows, "
    f"count(*) FILTER (WHERE {is_alcohol}) AS recorded_alcohol_factor_crashes "
    f"FROM {table} WHERE crash_date >= DATE '2013-01-01' "
    f"AND crash_date < DATE '2026-01-01' GROUP BY 1 ORDER BY 1"
).df()
values["recorded_alcohol_factor_share_pct"] = (
    values["recorded_alcohol_factor_crashes"] / values["total_crash_rows"] * 100
)

count_values = values[["year", "recorded_alcohol_factor_crashes", "total_crash_rows"]]
count_values.to_csv(OUT / "values_1.csv", index=False)
share_values = values[["year", "recorded_alcohol_factor_share_pct", "recorded_alcohol_factor_crashes", "total_crash_rows"]]
share_values.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

plt.figure(figsize=(10, 5.8))
plt.plot(values["year"], values["recorded_alcohol_factor_crashes"], marker="o", linewidth=2, color="#a23b3b")
plt.xticks(values["year"], rotation=45)
plt.ylabel("Crash rows")
plt.xlabel("Crash year")
plt.title("Annual count with a recorded alcohol contributing factor\nNYC police-reported motor vehicle crashes, complete years 2013–2025")
plt.grid(axis="y", alpha=0.25)
plt.figtext(
    0.01, 0.01,
    "Any of five contributing-factor fields exactly 'Alcohol Involvement'; partial 2012/2026 excluded.\n"
    "Police-recorded factor labels can be missing or Unspecified and do not establish causation.",
    ha="left", fontsize=8,
)
plt.tight_layout(rect=(0, 0.08, 1, 1))
plt.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close()

plt.figure(figsize=(10, 5.8))
plt.plot(values["year"], values["recorded_alcohol_factor_share_pct"], marker="o", linewidth=2, color="#245c8a")
plt.xticks(values["year"], rotation=45)
plt.ylabel("Share of all crash rows (%)")
plt.xlabel("Crash year")
plt.title("Annual share with a recorded alcohol contributing factor\nAll NYC police-reported motor vehicle crash rows, complete years 2013–2025")
plt.grid(axis="y", alpha=0.25)
plt.figtext(
    0.01, 0.01,
    "Numerator: any of five factor fields exactly 'Alcohol Involvement'; denominator: all crash rows in year.\n"
    "Partial 2012/2026 excluded; police-recorded labels can be missing or Unspecified and do not establish causation.",
    ha="left", fontsize=8,
)
plt.tight_layout(rect=(0, 0.08, 1, 1))
plt.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close()
