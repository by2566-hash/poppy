from datetime import date, timedelta

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

DATA = "data/crashes.parquet"
YEARS = range(2012, 2026)


def first_sunday_in_november(year):
    first = date(year, 11, 1)
    return first + timedelta(days=(6 - first.weekday()) % 7)


con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT crash_date FROM read_parquet('{DATA}')")
records = []
for year in YEARS:
    transition = first_sunday_in_november(year)
    windows = {
        "Before": (transition - timedelta(days=7), transition),
        "After": (transition + timedelta(days=1), transition + timedelta(days=8)),
    }
    for period, (start, end) in windows.items():
        crash_rows = con.execute(
            "SELECT count(*) FROM crashes WHERE crash_date >= ? AND crash_date < ?",
            [start, end],
        ).fetchone()[0]
        records.append(
            {
                "year": year,
                "period": period,
                "window_start": start.isoformat(),
                "window_end": (end - timedelta(days=1)).isoformat(),
                "days": 7,
                "crash_rows": crash_rows,
                "crashes_per_day": crash_rows / 7,
            }
        )

by_year = pd.DataFrame(records)
by_year.to_csv("out/values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(10.5, 5.8))
for period, color, marker in [("Before", "#537895", "o"), ("After", "#c34e52", "s")]:
    series = by_year[by_year.period == period]
    ax.plot(series.year, series.crashes_per_day, marker=marker, linewidth=2,
            markersize=5, color=color, label=period)
ax.set_title("Police-reported NYC crashes per day\nMatched 7-day windows before and after November fall-back (2012–2025)", pad=14)
ax.set_xlabel("Year")
ax.set_ylabel("Reported crash rows per calendar day")
ax.set_xticks(list(YEARS))
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.legend(title="Window")
fig.text(0.01, 0.01, "Each window is 7 dates; transition Sunday omitted. Counts are not adjusted for traffic exposure and do not establish causation.", fontsize=8)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig("out/option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

pooled = (
    by_year.groupby("period", sort=False)
    .agg(years=("year", "nunique"), days=("days", "sum"), crash_rows=("crash_rows", "sum"))
    .reset_index()
)
pooled["crashes_per_day"] = pooled.crash_rows / pooled.days
pooled.to_csv("out/values_2.csv", index=False)

fig, ax = plt.subplots(figsize=(7.5, 5.5))
bars = ax.bar(pooled.period, pooled.crashes_per_day, color=["#537895", "#c34e52"], width=0.58)
for bar, value in zip(bars, pooled.crashes_per_day):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(), f"{value:.1f}",
            ha="center", va="bottom", fontsize=11)
ax.set_title("Pooled police-reported NYC crashes per day\n98 dates before vs 98 dates after November fall-back (2012–2025)", pad=14)
ax.set_ylabel("Reported crash rows per calendar day")
ax.set_xlabel("Window (transition Sundays omitted)")
ax.grid(axis="y", alpha=0.25)
fig.text(0.01, 0.01, "Each pooled window includes 7 dates in each of 14 years. Counts are not adjusted for traffic exposure and do not establish causation.", fontsize=8)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig("out/option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
