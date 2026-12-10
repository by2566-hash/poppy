from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"

# Use only the final plan's years and columns. Date bounds for the calendar-day
# denominator come from all dated rows; rows with missing or negative outcome
# values are then excluded from the serious-crash classification/population.
df = duckdb.sql(
    f"""
    SELECT crash_date, number_of_persons_injured, number_of_persons_killed
    FROM read_parquet('{PARQUET.as_posix()}')
    WHERE crash_date >= DATE '2012-01-01'
      AND crash_date < DATE '2026-01-01'
    """
).df()

date_bounds = (
    df.groupby(df["crash_date"].dt.year)["crash_date"]
    .agg(first_date="min", last_date="max")
    .rename_axis("year")
    .reset_index()
)
df = df.loc[
    df["number_of_persons_injured"].notna()
    & df["number_of_persons_killed"].notna()
    & df["number_of_persons_injured"].ge(0)
    & df["number_of_persons_killed"].ge(0)
].copy()

df["year"] = df["crash_date"].dt.year
df["day_type"] = df["crash_date"].dt.dayofweek.map(
    lambda weekday: "Weekend (Sat-Sun)" if weekday >= 5 else "Weekday (Mon-Fri)"
)
df["serious_crash"] = (
    df["number_of_persons_injured"].gt(0)
    | df["number_of_persons_killed"].gt(0)
)

grouped = (
    df.groupby(["year", "day_type"], observed=True)
    .agg(eligible_crashes=("serious_crash", "size"), serious_crashes=("serious_crash", "sum"))
    .reset_index()
)

calendar_rows = []
for row in date_bounds.itertuples(index=False):
    days = pd.date_range(row.first_date, row.last_date, freq="D")
    for day_type, predicate in (
        ("Weekday (Mon-Fri)", lambda day: day.dayofweek < 5),
        ("Weekend (Sat-Sun)", lambda day: day.dayofweek >= 5),
    ):
        calendar_rows.append(
            {
                "year": row.year,
                "day_type": day_type,
                "calendar_days": sum(predicate(day) for day in days),
            }
        )

values = grouped.merge(pd.DataFrame(calendar_rows), on=["year", "day_type"], how="left")
values["serious_crashes_per_calendar_day"] = values["serious_crashes"] / values["calendar_days"]
values["serious_crash_share"] = values["serious_crashes"] / values["eligible_crashes"]
values["serious_crash_share_percent"] = values["serious_crash_share"] * 100
values = values.sort_values(["year", "day_type"])

option1_columns = [
    "year", "day_type", "serious_crashes", "calendar_days", "serious_crashes_per_calendar_day"
]
option2_columns = [
    "year", "day_type", "serious_crashes", "eligible_crashes", "serious_crash_share",
    "serious_crash_share_percent"
]
values[option1_columns].to_csv(OUT / "values_1.csv", index=False)
values[option2_columns].to_csv(OUT / "values_2.csv", index=False)

colors = {"Weekday (Mon-Fri)": "#2563a6", "Weekend (Sat-Sun)": "#d97706"}

fig, ax = plt.subplots(figsize=(10.5, 5.8), constrained_layout=True)
for day_type in ("Weekday (Mon-Fri)", "Weekend (Sat-Sun)"):
    subset = values.loc[values["day_type"] == day_type]
    ax.plot(
        subset["year"],
        subset["serious_crashes_per_calendar_day"],
        marker="o",
        markersize=4,
        linewidth=2,
        label=day_type,
        color=colors[day_type],
    )
ax.set_title(
    "Injury- or death-involved police-reported crashes per calendar day\n"
    "NYC crashes, 2012-2025"
)
ax.set_xlabel("Calendar year")
ax.set_ylabel("Serious crashes per calendar day")
ax.set_ylim(bottom=0)
ax.set_xticks(sorted(values["year"].unique()))
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.legend(frameon=False)
fig.text(
    0.01,
    -0.02,
    "Serious = at least one person injured or killed. Police reports do not measure travel exposure; 2012 is partial; 2026 is excluded.",
    ha="left",
    fontsize=8,
)
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10.5, 5.8), constrained_layout=True)
for day_type in ("Weekday (Mon-Fri)", "Weekend (Sat-Sun)"):
    subset = values.loc[values["day_type"] == day_type]
    ax.plot(
        subset["year"],
        subset["serious_crash_share_percent"],
        marker="o",
        markersize=4,
        linewidth=2,
        label=day_type,
        color=colors[day_type],
    )
ax.set_title(
    "Share of police-reported crashes involving injury or death\n"
    "NYC crashes, 2012-2025"
)
ax.set_xlabel("Calendar year")
ax.set_ylabel("Serious crashes / eligible crash records (%)")
ax.set_ylim(bottom=0)
ax.set_xticks(sorted(values["year"].unique()))
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.legend(frameon=False)
fig.text(
    0.01,
    -0.02,
    "Serious = at least one person injured or killed. Police reports do not measure travel exposure; 2012 is partial; 2026 is excluded.",
    ha="left",
    fontsize=8,
)
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
