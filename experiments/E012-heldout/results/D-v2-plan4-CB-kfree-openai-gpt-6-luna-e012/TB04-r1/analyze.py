from datetime import date, timedelta
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
YEARS = list(range(2012, 2026))


def fallback_sunday(year):
    nov1 = date(year, 11, 1)
    return nov1 + timedelta(days=(6 - nov1.weekday()) % 7)


con = duckdb.connect()
daily_rows = []
for year in YEARS:
    sunday = fallback_sunday(year)
    for relative_day in range(-7, 7):
        day = sunday + timedelta(days=relative_day)
        count = con.execute(
            "SELECT count(*) FROM read_parquet(?) WHERE crash_date = ?",
            [str(DATA), day],
        ).fetchone()[0]
        daily_rows.append(
            {
                "year": year,
                "fallback_sunday": sunday,
                "relative_day": relative_day,
                "crash_date": day,
                "crash_records": int(count),
                "period": "Before fallback" if relative_day < 0 else "Starting on fallback",
            }
        )
con.close()
daily = pd.DataFrame(daily_rows)

# Framing 1: pooled mean daily crash count in the two equal seven-day periods.
period_order = ["Before fallback", "Starting on fallback"]
summary = (
    daily.groupby("period", sort=False)
    .agg(crash_records=("crash_records", "sum"), calendar_dates=("crash_date", "count"))
    .reindex(period_order)
    .reset_index()
)
summary["mean_crashes_per_calendar_day"] = summary["crash_records"] / summary["calendar_dates"]
summary["years"] = "2012-2025"
summary["period_definition"] = [
    "Seven dates immediately before fallback Sunday, excluding Sunday",
    "Fallback Sunday through the following Saturday, inclusive",
]
summary.to_csv(OUT / "values_1.csv", index=False, float_format="%.4f")

fig, ax = plt.subplots(figsize=(8.4, 5.2))
colors = ["#537895", "#d97732"]
bars = ax.bar(
    ["7 days before", "Fallback day + next 6 days"],
    summary["mean_crashes_per_calendar_day"],
    color=colors,
    width=0.62,
)
ax.bar_label(bars, fmt="%.1f", padding=5, fontsize=11)
ax.set_ylabel("Mean police-reported crashes per calendar day")
ax.set_title("NYC police-reported motor vehicle crashes per day\nBefore vs. after the November clock fallback (2012–2025)", pad=18)
ax.text(
    0.5,
    1.015,
    "14 complete fallbacks; each bar pools 7 dates per year. Descriptive comparison, not evidence of causation.",
    transform=ax.transAxes,
    ha="center",
    va="bottom",
    fontsize=9,
    color="#444444",
)
ax.spines[["top", "right"]].set_visible(False)
ax.set_ylim(0, max(summary["mean_crashes_per_calendar_day"]) * 1.18)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

# Framing 2: mean daily crash count for each date relative to fallback Sunday.
relative = (
    daily.groupby("relative_day")
    .agg(crash_records=("crash_records", "sum"), comparable_dates=("crash_date", "count"))
    .reset_index()
)
relative["mean_crashes_per_calendar_day"] = relative["crash_records"] / relative["comparable_dates"]
relative["relative_day_label"] = relative["relative_day"].map(
    lambda d: "Fallback Sunday (0)" if d == 0 else f"{d:+d}"
)
relative["years"] = "2012-2025"
relative["day_definition"] = relative["relative_day"].map(
    lambda d: "Fallback Sunday" if d == 0 else f"{abs(d)} calendar day{'s' if abs(d) != 1 else ''} {'before' if d < 0 else 'after'} fallback Sunday"
)
relative.to_csv(OUT / "values_2.csv", index=False, float_format="%.4f")

fig, ax = plt.subplots(figsize=(10, 5.5))
x = relative["relative_day"].to_numpy()
y = relative["mean_crashes_per_calendar_day"].to_numpy()
ax.plot(x, y, marker="o", linewidth=2.2, color="#356f8a")
ax.axvline(0, color="#d97732", linestyle="--", linewidth=1.5, label="Fallback Sunday (day 0)")
ax.set_xticks(range(-7, 7), [f"{n:+d}" if n != 0 else "0\nSun" for n in range(-7, 7)])
ax.set_xlabel("Calendar day relative to fallback Sunday (0); -7 to -1 before, 0 to +6 starting on it")
ax.set_ylabel("Mean police-reported crashes per calendar day")
ax.set_title("NYC police-reported motor vehicle crashes per day\nBy calendar day around the November clock fallback (2012–2025)", pad=18)
ax.text(
    0.5,
    1.015,
    "Each point averages the same relative date across 14 years. Descriptive pattern, not evidence of causation.",
    transform=ax.transAxes,
    ha="center",
    va="bottom",
    fontsize=9,
    color="#444444",
)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, loc="best")
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
