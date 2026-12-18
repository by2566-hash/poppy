from datetime import date, timedelta

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


SOURCE = "data/crashes.parquet"
START_YEAR = 2012
END_YEAR = 2025

# Read only the date and outcome-count columns used in both finalized plans.
data = duckdb.connect().execute(
    """SELECT crash_date, number_of_persons_injured,
              number_of_persons_killed
       FROM read_parquet(?)""",
    [SOURCE],
).df()
data = data.loc[data["crash_date"].notna()].copy()
data["year"] = data["crash_date"].dt.year
data = data.loc[data["year"].between(START_YEAR, END_YEAR)].copy()
data["day_type"] = data["crash_date"].dt.weekday.map(
    lambda weekday: "Weekday" if weekday < 5 else "Weekend"
)

# Both plans exclude rows whose injury/fatality status cannot be classified.
eligible = (
    data["number_of_persons_injured"].notna()
    & data["number_of_persons_killed"].notna()
    & data["number_of_persons_injured"].ge(0)
    & data["number_of_persons_killed"].ge(0)
)
data = data.loc[eligible].copy()
data["injury_or_fatality_crash"] = (
    data["number_of_persons_injured"].gt(0)
    | data["number_of_persons_killed"].gt(0)
)

# Plan 1: annual counts divided by matching weekday/weekend calendar dates.
records = []
for year, rows in data.groupby("year"):
    first = rows["crash_date"].min().date()
    last = rows["crash_date"].max().date()
    day_denominators = {"Weekday": 0, "Weekend": 0}
    current = first
    while current <= last:
        key = "Weekday" if current.weekday() < 5 else "Weekend"
        day_denominators[key] += 1
        current += timedelta(days=1)

    for day_type in ["Weekday", "Weekend"]:
        group = rows.loc[rows["day_type"] == day_type]
        serious_crashes = int(group["injury_or_fatality_crash"].sum())
        days = day_denominators[day_type]
        records.append(
            {
                "year": int(year),
                "day_type": day_type,
                "injury_or_fatality_crashes": serious_crashes,
                "eligible_crash_rows": int(len(group)),
                "calendar_days": days,
                "crashes_per_calendar_day": serious_crashes / days,
                "period_start": first.isoformat(),
                "period_end": last.isoformat(),
            }
        )

per_day = pd.DataFrame(records)
per_day.to_csv("out/values_1.csv", index=False, float_format="%.6f")

fig, ax = plt.subplots(figsize=(10, 5.8))
for day_type, color, marker in [
    ("Weekday", "#2b6f9c", "o"),
    ("Weekend", "#d47b25", "s"),
]:
    subset = per_day.loc[per_day["day_type"] == day_type]
    ax.plot(
        subset["year"],
        subset["crashes_per_calendar_day"],
        label=day_type,
        color=color,
        marker=marker,
        linewidth=2,
        markersize=4,
    )
ax.set_title(
    "Injury-or-fatality police-reported crashes per calendar day\nNYC, 2012–2025"
)
ax.set_xlabel("Year")
ax.set_ylabel("Eligible crashes per calendar day")
ax.set_xticks(sorted(per_day["year"].unique()))
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.legend(title="Crash date")
fig.text(
    0.01,
    0.01,
    "Injury-or-fatality is a reported-count proxy, not clinical severity; 2012 is Jul–Dec; 2026 omitted; no traffic-exposure denominator.",
    ha="left",
    fontsize=8,
)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig("out/option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

# Plan 2: among eligible reported crashes, the share with injury or fatality.
share = (
    data.groupby(["year", "day_type"], as_index=False)
    .agg(
        injury_or_fatality_crashes=("injury_or_fatality_crash", "sum"),
        eligible_crash_rows=("injury_or_fatality_crash", "size"),
    )
)
share["share_injury_or_fatality"] = (
    share["injury_or_fatality_crashes"] / share["eligible_crash_rows"]
)
share["share_percent"] = 100 * share["share_injury_or_fatality"]
share.to_csv("out/values_2.csv", index=False, float_format="%.6f")

fig, ax = plt.subplots(figsize=(10, 5.8))
for day_type, color, marker in [
    ("Weekday", "#2b6f9c", "o"),
    ("Weekend", "#d47b25", "s"),
]:
    subset = share.loc[share["day_type"] == day_type]
    ax.plot(
        subset["year"],
        subset["share_percent"],
        label=day_type,
        color=color,
        marker=marker,
        linewidth=2,
        markersize=4,
    )
ax.set_title(
    "Share of eligible police-reported crashes with injury or fatality\nNYC, 2012–2025"
)
ax.set_xlabel("Year")
ax.set_ylabel("Crashes with injury or fatality (%)")
ax.set_xticks(sorted(share["year"].unique()))
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.legend(title="Crash date")
fig.text(
    0.01,
    0.01,
    "Among crashes with known, nonnegative person counts; injury/fatality is not clinical severity; 2012 is Jul–Dec; 2026 omitted; no exposure denominator.",
    ha="left",
    fontsize=8,
)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig("out/option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print("Saved out/option_1.png, out/values_1.csv, out/option_2.png, out/values_2.csv")
