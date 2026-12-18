from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
DATA = str(ROOT / "data" / "crashes.parquet")
YEARS = (2013, 2025)

motorcycle_match = " OR ".join(
    f"contains(upper(trim(coalesce(vehicle_type_code{i}, ''))), 'MOTORCYCLE')"
    for i in range(1, 6)
)
query = f"""
SELECT
    year(crash_date)::INTEGER AS year,
    count(*)::BIGINT AS all_crash_rows,
    count(*) FILTER (WHERE {motorcycle_match})::BIGINT AS motorcycle_crash_rows
FROM read_parquet(?)
WHERE crash_date >= DATE '2013-01-01'
  AND crash_date < DATE '2026-01-01'
GROUP BY year
ORDER BY year
"""
with duckdb.connect() as con:
    values = con.execute(query, [DATA]).df()

expected_years = list(range(YEARS[0], YEARS[1] + 1))
if values["year"].tolist() != expected_years:
    raise ValueError(f"Expected complete years {expected_years}, found {values['year'].tolist()}")
values["motorcycle_crash_share_percent"] = (
    100 * values["motorcycle_crash_rows"] / values["all_crash_rows"]
)

values[["year", "motorcycle_crash_rows"]].to_csv(OUT / "values_1.csv", index=False)
values[["year", "motorcycle_crash_rows", "all_crash_rows", "motorcycle_crash_share_percent"]].to_csv(
    OUT / "values_2.csv", index=False, float_format="%.6f"
)

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})

fig, ax = plt.subplots(figsize=(10.8, 6.3))
ax.plot(values["year"], values["motorcycle_crash_rows"], color="#174a7e", marker="o", linewidth=2.6, markersize=5)
ax.set_title("Annual count of NYC police-reported crashes with a vehicle labeled MOTORCYCLE\n2013–2025", loc="left", fontsize=15, fontweight="bold", pad=16)
ax.set_ylabel("Crash records")
ax.set_xlabel("Calendar year")
ax.set_xticks(expected_years)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", color="#d8dee6", linewidth=0.8)
ax.spines[["top", "right"]].set_visible(False)
for year, value in zip(values["year"], values["motorcycle_crash_rows"]):
    ax.annotate(f"{int(value):,}", (year, value), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=8, color="#174a7e")
fig.text(0.1, 0.025, "One row per crash; a crash is counted once if any of five vehicle-type fields contains MOTORCYCLE. Not exposure-adjusted; 23,591 rows had all five fields missing or placeholders.", fontsize=8, color="#444444")
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10.8, 6.3))
ax.plot(values["year"], values["motorcycle_crash_share_percent"], color="#ad4d24", marker="o", linewidth=2.6, markersize=5)
ax.set_title("Annual share of NYC police-reported crash records with a vehicle labeled MOTORCYCLE\n2013–2025", loc="left", fontsize=15, fontweight="bold", pad=16)
ax.set_ylabel("Share of all crash records (%)")
ax.set_xlabel("Calendar year")
ax.set_xticks(expected_years)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", color="#d8dee6", linewidth=0.8)
ax.spines[["top", "right"]].set_visible(False)
for year, value in zip(values["year"], values["motorcycle_crash_share_percent"]):
    ax.annotate(f"{value:.2f}%", (year, value), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=8, color="#8b3e1d")
fig.text(0.1, 0.025, "Numerator: crash records with any MOTORCYCLE label; denominator: all crash records that year. Not a risk rate; 23,591 records with all five vehicle fields missing/placeholders remain in the denominator.", fontsize=8, color="#444444")
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
