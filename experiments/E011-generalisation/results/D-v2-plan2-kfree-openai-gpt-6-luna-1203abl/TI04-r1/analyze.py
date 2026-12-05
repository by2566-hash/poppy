from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"

con = duckdb.connect()
source = f"read_parquet('{PARQUET.as_posix()}')"
annual = con.execute(
    f"""
    SELECT year(crash_date) AS year,
           sum(number_of_persons_killed) FILTER (WHERE number_of_persons_killed IS NOT NULL)
               AS recorded_people_killed,
           count(*) FILTER (WHERE number_of_persons_killed IS NOT NULL)
               AS included_crash_records
    FROM {source}
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY year
    ORDER BY year
    """
).df()
annual["year"] = annual["year"].astype(int)
annual["recorded_people_killed"] = annual["recorded_people_killed"].astype(int)
annual["included_crash_records"] = annual["included_crash_records"].astype(int)
annual.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.8))
fig.subplots_adjust(top=0.79, bottom=0.18)
ax.plot(annual["year"], annual["recorded_people_killed"], marker="o", linewidth=2.4, color="#155E75")
ax.set_title("Annual recorded people killed in police-reported NYC motor-vehicle crashes", loc="left", fontsize=13, weight="bold", pad=15)
fig.text(0.125, 0.91, "2013-2025 | Observed counts, not lives attributable to Vision Zero; 2014 is mixed; 36 missing death counts excluded.", fontsize=8.5, color="#555555")
ax.set_xlabel("Calendar year of crash")
ax.set_ylabel("People recorded killed (annual total)")
ax.set_xticks(annual["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.spines[["top", "right"]].set_visible(False)
fig.savefig(OUT / "option_1.png", dpi=180)
plt.close(fig)

baseline = int(annual.loc[annual["year"] == 2013, "recorded_people_killed"].iloc[0])
comparison = annual[["year", "recorded_people_killed", "included_crash_records"]].copy()
comparison["difference_from_2013"] = comparison["recorded_people_killed"] - baseline
comparison.to_csv(OUT / "values_2.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.8))
fig.subplots_adjust(top=0.79, bottom=0.18)
colors = ["#B45309" if value > 0 else "#0F766E" for value in comparison["difference_from_2013"]]
ax.bar(comparison["year"], comparison["difference_from_2013"], color=colors, width=0.72)
ax.axhline(0, color="#333333", linewidth=1)
ax.set_title("Annual recorded-death difference from 2013 in police-reported NYC crashes", loc="left", fontsize=13, weight="bold", pad=15)
fig.text(0.125, 0.91, "Annual total minus 2013 total | Descriptive, not lives saved by Vision Zero; 2014 is mixed; 36 missing death counts excluded.", fontsize=8.5, color="#555555")
ax.set_xlabel("Calendar year of crash")
ax.set_ylabel("Difference in people recorded killed vs 2013")
ax.set_xticks(comparison["year"])
ax.set_ylim(int(comparison["difference_from_2013"].min()) - 5, 10)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.spines[["top", "right"]].set_visible(False)
fig.savefig(OUT / "option_2.png", dpi=180)
plt.close(fig)

print(annual.to_string(index=False))
print(f"\n2013 baseline: {baseline}; 2025 difference: {int(comparison.loc[comparison['year'] == 2025, 'difference_from_2013'].iloc[0])}")
