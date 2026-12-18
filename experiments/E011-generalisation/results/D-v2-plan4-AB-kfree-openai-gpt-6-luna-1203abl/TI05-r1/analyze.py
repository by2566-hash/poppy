import calendar
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
YEARS = [2022, 2023, 2024, 2025]
MONTHS = list(range(1, 13))
PARQUET = str(DATA).replace("'", "''")


def complete_month_grid(frame, index_columns):
    if index_columns == ["year"]:
        idx = pd.MultiIndex.from_product([YEARS, MONTHS], names=["year", "month"])
    else:
        classes = [
            "South-Manhattan latitude proxy",
            "At/north of latitude cutoff",
            "Location unavailable/invalid",
        ]
        idx = pd.MultiIndex.from_product([YEARS, MONTHS, classes], names=["year", "month", "latitude_class"])
    return frame.set_index(idx.names).reindex(idx, fill_value=0).reset_index()


con = duckdb.connect()

# Option 1: every Manhattan crash row in each calendar month.
monthly = con.execute(
    f"""SELECT year(crash_date)::INTEGER AS year,
                     month(crash_date)::INTEGER AS month,
                     count(*)::BIGINT AS crash_count
              FROM read_parquet('{PARQUET}')
              WHERE crash_date >= DATE '2022-01-01'
                AND crash_date < DATE '2026-01-01'
                AND lower(trim(borough)) = 'manhattan'
              GROUP BY 1, 2"""
).df()
monthly = complete_month_grid(monthly, ["year"])
monthly.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.5))
for year in YEARS:
    part = monthly[monthly.year == year]
    ax.plot(part.month, part.crash_count, marker="o", linewidth=2, label=str(year))
ax.set_xticks(MONTHS, [calendar.month_abbr[m] for m in MONTHS])
ax.set_ylabel("Reported crash rows")
ax.set_xlabel("Calendar month")
ax.set_title("Reported Manhattan crash counts by calendar month")
fig.text(
    0.5,
    0.01,
    "2022–2025; counts are not risk per vehicle, and Manhattan borough is broader than the toll zone.",
    ha="center",
    fontsize=9,
)
ax.legend(title="Calendar year", ncol=4, frameon=False)
ax.grid(axis="y", alpha=0.25)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180)
plt.close(fig)

# Option 2: rough south-Manhattan proxy, comparison area, and location unavailable.
lat_monthly = con.execute(
    f"""WITH manhattan AS (
                 SELECT year(crash_date)::INTEGER AS year,
                        month(crash_date)::INTEGER AS month,
                        latitude
                 FROM read_parquet('{PARQUET}')
                 WHERE crash_date >= DATE '2022-01-01'
                   AND crash_date < DATE '2026-01-01'
                   AND lower(trim(borough)) = 'manhattan'
             ), classified AS (
                 SELECT year, month,
                        CASE WHEN latitude IS NULL OR latitude = 0
                                   OR latitude < -90 OR latitude > 90
                             THEN 'Location unavailable/invalid'
                             WHEN latitude < 40.77 THEN 'South-Manhattan latitude proxy'
                             ELSE 'At/north of latitude cutoff'
                        END AS latitude_class
                 FROM manhattan
             )
             SELECT year, month, latitude_class, count(*)::BIGINT AS crash_count
             FROM classified
             GROUP BY 1, 2, 3"""
).df()
lat_monthly = complete_month_grid(lat_monthly, ["year", "month", "latitude_class"])
lat_monthly.to_csv(OUT / "values_2.csv", index=False)

classes = [
    "South-Manhattan latitude proxy",
    "At/north of latitude cutoff",
    "Location unavailable/invalid",
]
fig, axes = plt.subplots(2, 2, figsize=(12, 8), sharex=True, sharey=True)
for year, ax in zip(YEARS, axes.flat):
    part = lat_monthly[lat_monthly.year == year]
    for location_class in classes:
        series = part[part.latitude_class == location_class]
        ax.plot(series.month, series.crash_count, marker="o", linewidth=1.8, label=location_class)
    ax.set_title(str(year))
    ax.set_xticks(MONTHS, [calendar.month_abbr[m] for m in MONTHS])
    ax.grid(axis="y", alpha=0.25)
    ax.set_ylabel("Reported crash rows")
fig.suptitle("Monthly Manhattan crash counts by latitude class", y=0.98)
fig.text(
    0.5,
    0.015,
    "South proxy: latitude < 40.77°N. This is not the toll-zone boundary; counts are not risk per vehicle.",
    ha="center",
    fontsize=9,
)
handles, labels = axes.flat[0].get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 0.04))
fig.tight_layout(rect=(0, 0.09, 1, 0.95))
fig.savefig(OUT / "option_2.png", dpi=180)
plt.close(fig)
con.close()
