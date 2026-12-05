from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
YEARS = range(2012, 2026)


def first_sunday_november(year):
    nov1 = date(year, 11, 1)
    return nov1 + timedelta(days=(6 - nov1.weekday()) % 7)


windows = []
selected_dates = set()
for year in YEARS:
    transition = first_sunday_november(year)
    for relative_day in list(range(-28, 0)) + list(range(1, 29)):
        selected_dates.add(transition + timedelta(days=relative_day))
    windows.append((year, transition))

con = duckdb.connect()
placeholders = ", ".join("?" for _ in selected_dates)
rows = con.execute(
    f"SELECT crash_date FROM read_parquet(?) WHERE crash_date IN ({placeholders})",
    [str(PARQUET), *sorted(selected_dates)],
).fetchall()
con.close()
counts = Counter(row[0] for row in rows)

# Option 1: pooled mean crash rows per date in the two equally sized phases.
phase_values = defaultdict(lambda: {"crash_rows": 0, "calendar_dates": 0})
for year, transition in windows:
    for phase, offsets in [("Pre", range(-28, 0)), ("Post", range(1, 29))]:
        for offset in offsets:
            observed_date = transition + timedelta(days=offset)
            phase_values[phase]["crash_rows"] += counts[observed_date]
            phase_values[phase]["calendar_dates"] += 1

option1 = pd.DataFrame(
    [
        {
            "period": phase,
            "crash_rows": values["crash_rows"],
            "calendar_dates": values["calendar_dates"],
            "mean_crashes_per_calendar_date": values["crash_rows"] / values["calendar_dates"],
        }
        for phase, values in [("Pre", phase_values["Pre"]), ("Post", phase_values["Post"])]
    ]
)
option1.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(8.4, 5.2))
bars = ax.bar(
    option1["period"],
    option1["mean_crashes_per_calendar_date"],
    color=["#547aa5", "#d07a38"],
    width=0.58,
)
ax.bar_label(bars, fmt="%.1f", padding=5, fontsize=11)
ax.set_ylabel("Mean police-reported crashes per calendar date")
ax.set_title("NYC crashes per day before and after November fall-back", loc="left", fontsize=15, pad=26)
ax.text(
    0,
    1.015,
    "All recorded NYC crashes · 28 dates on each side × 14 years (2012–2025)",
    transform=ax.transAxes,
    fontsize=9.5,
    color="#444444",
)
ax.text(
    0,
    -0.19,
    "Descriptive comparison; excludes the transition Sunday and does not control for seasonal factors or establish causation.",
    transform=ax.transAxes,
    fontsize=8.5,
    color="#555555",
)
ax.spines[["top", "right"]].set_visible(False)
ax.set_ylim(0, option1["mean_crashes_per_calendar_date"].max() * 1.2)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

# Option 2: align each daily crash count to its distance from fall-back and average
# each relative-day position over the same 14 complete years.
relative = defaultdict(lambda: {"crash_rows": 0, "year_dates": 0})
for year, transition in windows:
    for offset in list(range(-28, 0)) + list(range(1, 29)):
        observed_date = transition + timedelta(days=offset)
        relative[offset]["crash_rows"] += counts[observed_date]
        relative[offset]["year_dates"] += 1

option2 = pd.DataFrame(
    [
        {
            "relative_day": offset,
            "crash_rows": relative[offset]["crash_rows"],
            "year_dates": relative[offset]["year_dates"],
            "mean_crashes_per_date": relative[offset]["crash_rows"] / relative[offset]["year_dates"],
            "period": "Pre" if offset < 0 else "Post",
        }
        for offset in list(range(-28, 0)) + list(range(1, 29))
    ]
)
option2.to_csv(OUT / "values_2.csv", index=False)

# Cross-check the plotted counts against the per-year population counts saved
# during the data check, and confirm that every plotted mean uses its planned
# calendar-date denominator.
check_facts = pd.read_csv(OUT / "check_1.csv")
for phase in ("Pre", "Post"):
    checked_rows = check_facts.loc[
        check_facts["fact"].str.endswith(f"{phase.lower()} phase selected/grouped value (crash rows)"),
        "value",
    ].astype(int).sum()
    plotted_rows = int(option1.loc[option1["period"] == phase, "crash_rows"].iloc[0])
    assert checked_rows == plotted_rows, (phase, checked_rows, plotted_rows)
assert (option1["calendar_dates"] == 392).all()
assert (option2["year_dates"] == 14).all()
for phase, total in [("Pre", phase_values["Pre"]["crash_rows"]), ("Post", phase_values["Post"]["crash_rows"])]:
    assert int(option2.loc[option2["period"] == phase, "crash_rows"].sum()) == total

fig, ax = plt.subplots(figsize=(10.4, 5.6))
for period, color in [("Pre", "#547aa5"), ("Post", "#d07a38")]:
    series = option2[option2["period"] == period]
    ax.plot(
        series["relative_day"],
        series["mean_crashes_per_date"],
        color=color,
        linewidth=2,
        marker="o",
        markersize=3.5,
        label=f"{period} fall-back",
    )
ax.axvline(0, color="#777777", linestyle="--", linewidth=1)
ax.text(0.7, ax.get_ylim()[1] * 0.985, "transition day excluded", va="top", fontsize=8, color="#555555")
ax.set_xticks([-28, -21, -14, -7, -1, 1, 7, 14, 21, 28])
ax.set_xlabel("Calendar days from the first Sunday in November (fall-back)")
ax.set_ylabel("Mean police-reported crashes per date")
ax.set_title("NYC daily crash counts around November fall-back", loc="left", fontsize=15, pad=26)
ax.text(
    0,
    1.015,
    "All recorded NYC crashes · each point averages 14 matching relative dates (2012–2025)",
    transform=ax.transAxes,
    fontsize=9.5,
    color="#444444",
)
ax.text(
    0,
    -0.19,
    "Descriptive daily pattern; excludes the transition Sunday and does not control for seasonal factors or establish causation.",
    transform=ax.transAxes,
    fontsize=8.5,
    color="#555555",
)
ax.legend(frameon=False, loc="upper right")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
