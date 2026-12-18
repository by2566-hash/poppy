from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
parquet_path = str(ROOT / "data/crashes.parquet").replace("'", "''")
db = duckdb.connect()

values = db.execute(
    f"""
    SELECT YEAR(crash_date) AS year,
           COUNT(*) AS first_half_crashes_before_outcome_filter,
           COUNT(*) FILTER (WHERE number_of_persons_killed IS NULL) AS missing_killed_rows,
           COUNT(*) FILTER (WHERE number_of_persons_killed < 0) AS impossible_killed_rows,
           COUNT(*) FILTER (WHERE number_of_persons_killed IS NOT NULL
                              AND number_of_persons_killed >= 0) AS included_crash_rows,
           SUM(number_of_persons_killed) FILTER (WHERE number_of_persons_killed IS NOT NULL
                                                   AND number_of_persons_killed >= 0) AS persons_killed
    FROM read_parquet('{parquet_path}')
    WHERE YEAR(crash_date) BETWEEN 2013 AND 2025
      AND MONTH(crash_date) BETWEEN 1 AND 6
    GROUP BY year
    ORDER BY year
    """
).df()

expected_years = list(range(2013, 2026))
values = values.set_index("year").reindex(expected_years).rename_axis("year").reset_index()
if values["persons_killed"].isna().any() or values["included_crash_rows"].isna().any():
    raise ValueError("A planned first-half year has no usable crash outcome rows")
values["persons_killed"] = values["persons_killed"].astype("int64")
values["included_crash_rows"] = values["included_crash_rows"].astype("int64")
values["missing_killed_rows"] = values["missing_killed_rows"].fillna(0).astype("int64")
values["impossible_killed_rows"] = values["impossible_killed_rows"].fillna(0).astype("int64")
values["first_half_crashes_before_outcome_filter"] = values["first_half_crashes_before_outcome_filter"].astype("int64")
values["deaths_per_100_crashes"] = 100 * values["persons_killed"] / values["included_crash_rows"]

for option_id in (1, 2):
    values.to_csv(OUT / f"values_{option_id}.csv", index=False, float_format="%.6f")

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titleweight": "bold",
})

# Option 1: absolute count of reported deaths.
fig, ax = plt.subplots(figsize=(11.5, 6.2))
bars = ax.bar(values["year"], values["persons_killed"], color="#176B87", width=0.72)
ax.bar_label(bars, padding=3, fontsize=8, color="#263238")
ax.set_title("People killed in NYC police-reported crashes, January–June\n2013–2025 | total persons killed", loc="left", fontsize=16, pad=18)
ax.set_xlabel("Crash year")
ax.set_ylabel("Persons killed")
ax.set_xticks(values["year"])
ax.tick_params(axis="x", labelrotation=45)
ax.grid(axis="y", color="#D9E1E5", linewidth=0.8)
ax.set_axisbelow(True)
fig.text(0.12, 0.02, "2012 has no January–June records; 2026 ends June 11. Excludes 21 rows with missing fatality counts in 2013–2025.", fontsize=9, color="#53636B")
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

# Option 2: death count normalized by the number of usable reported crashes.
fig, ax = plt.subplots(figsize=(11.5, 6.2))
ax.plot(values["year"], values["deaths_per_100_crashes"], color="#A4432B", marker="o", linewidth=2.5, markersize=6)
for row in values.itertuples(index=False):
    ax.annotate(f"{row.deaths_per_100_crashes:.3f}", (row.year, row.deaths_per_100_crashes), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=8, color="#5C2C20")
ax.set_title("Deaths per 100 NYC police-reported crashes, January–June\n2013–2025 | persons killed ÷ crashes with known fatality count", loc="left", fontsize=15, pad=18)
ax.set_xlabel("Crash year")
ax.set_ylabel("Persons killed per 100 crashes")
ax.set_xticks(values["year"])
ax.tick_params(axis="x", labelrotation=45)
ax.set_ylim(bottom=0)
ax.grid(axis="y", color="#E4D9D5", linewidth=0.8)
ax.set_axisbelow(True)
fig.text(0.12, 0.02, "A crash-based ratio, not a traffic-exposure risk rate. 2012 has no January–June records; 2026 ends June 11; 21 unknown-outcome rows excluded.", fontsize=9, color="#6B514A")
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
