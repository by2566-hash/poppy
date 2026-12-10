import duckdb
import matplotlib.pyplot as plt
import pandas as pd

DATA = "data/crashes.parquet"
OUT = "out"

con = duckdb.connect()
result = con.execute(
    """
    SELECT year(crash_date) AS year,
           count(*) AS all_crashes,
           sum(CASE WHEN
               contributing_factor_vehicle_1 = 'Alcohol Involvement' OR
               contributing_factor_vehicle_2 = 'Alcohol Involvement' OR
               contributing_factor_vehicle_3 = 'Alcohol Involvement' OR
               contributing_factor_vehicle_4 = 'Alcohol Involvement' OR
               contributing_factor_vehicle_5 = 'Alcohol Involvement'
               THEN 1 ELSE 0 END) AS recorded_alcohol_crashes
    FROM read_parquet('data/crashes.parquet')
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year
    ORDER BY year
    """
).fetchdf()
result["percent_of_crashes"] = 100 * result.recorded_alcohol_crashes / result.all_crashes

count_values = result[["year", "recorded_alcohol_crashes"]].copy()
count_values.to_csv(f"{OUT}/values_1.csv", index=False)

plt.figure(figsize=(10, 5.6))
plt.plot(count_values.year, count_values.recorded_alcohol_crashes, marker="o", linewidth=2.2, color="#9c2f27")
plt.xticks(result.year, rotation=45)
plt.ylabel("Police-reported crashes per year")
plt.xlabel("Calendar year")
plt.title("Annual count of NYC crashes with recorded alcohol involvement\n2013–2025; full calendar years")
plt.grid(axis="y", alpha=0.25)
plt.figtext(
    0.5, 0.015,
    "Recorded when any vehicle contributing-factor field exactly says ‘Alcohol Involvement’; "
    "factor fields are often missing/Unspecified and completeness changes over time.",
    ha="center", fontsize=8.5, wrap=True
)
plt.tight_layout(rect=(0, 0.07, 1, 1))
plt.savefig(f"{OUT}/option_1.png", dpi=180)
plt.close()

share_values = result[["year", "recorded_alcohol_crashes", "all_crashes", "percent_of_crashes"]].copy()
share_values.to_csv(f"{OUT}/values_2.csv", index=False)

plt.figure(figsize=(10, 5.6))
plt.plot(result.year, result.percent_of_crashes, marker="o", linewidth=2.2, color="#315f8c")
plt.xticks(result.year, rotation=45)
plt.ylabel("Crashes with recorded alcohol involvement (%)")
plt.xlabel("Calendar year")
plt.title("Share of NYC police-reported crashes with recorded alcohol involvement\n2013–2025; all reported crashes are the denominator")
plt.grid(axis="y", alpha=0.25)
plt.figtext(
    0.5, 0.015,
    "Numerator requires an exact ‘Alcohol Involvement’ label in any vehicle factor field; "
    "missing/Unspecified factors and changing factor completeness can affect the share.",
    ha="center", fontsize=8.5, wrap=True
)
plt.tight_layout(rect=(0, 0.07, 1, 1))
plt.savefig(f"{OUT}/option_2.png", dpi=180)
plt.close()
