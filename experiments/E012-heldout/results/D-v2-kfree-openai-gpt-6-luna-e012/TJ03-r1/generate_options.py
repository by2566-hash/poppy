import json
import os

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


DATA = "data/crashes.parquet"
OUT = "out"
os.makedirs(OUT, exist_ok=True)

con = duckdb.connect()
annual = con.execute(
    """
    SELECT year(crash_date)::INTEGER AS year,
           SUM(COALESCE(number_of_persons_killed, 0))::INTEGER AS persons_killed,
           SUM(COALESCE(number_of_pedestrians_killed, 0))::INTEGER AS pedestrian_killed,
           SUM(COALESCE(number_of_cyclist_killed, 0))::INTEGER AS cyclist_killed,
           SUM(COALESCE(number_of_motorist_killed, 0))::INTEGER AS motorist_killed,
           SUM(CASE WHEN COALESCE(number_of_persons_killed, 0) > 0
                    THEN 1 ELSE 0 END)::INTEGER AS fatal_crashes
    FROM read_parquet(?)
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY year
    ORDER BY year
    """,
    [DATA],
).df()

# Option 1: annual total people killed.
values1 = annual[["year", "persons_killed"]]
values1.to_csv(f"{OUT}/values_1.csv", index=False)
fig, ax = plt.subplots(figsize=(9, 5.2))
ax.plot(values1.year, values1.persons_killed, color="#255f85", marker="o", linewidth=2.2)
ax.annotate(str(int(values1.iloc[0].persons_killed)),
            (values1.iloc[0].year, values1.iloc[0].persons_killed),
            xytext=(7, 8), textcoords="offset points", fontweight="bold")
ax.annotate(str(int(values1.iloc[-1].persons_killed)),
            (values1.iloc[-1].year, values1.iloc[-1].persons_killed),
            xytext=(7, 8), textcoords="offset points", fontweight="bold")
ax.set(title="People killed in reported NYC crashes, 2013–2025",
       xlabel="Calendar year", ylabel="People killed")
ax.set_xticks(values1.year)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.text(0.01, 0.02, "NYC only; other-city comparison unavailable in this dataset.",
        transform=ax.transAxes, fontsize=9, color="#555555")
fig.tight_layout()
fig.savefig(f"{OUT}/option_1.png", dpi=160)
plt.close(fig)

# Option 2: annual fatalities by road-user group.
groups = [
    ("Pedestrian", "pedestrian_killed", "#3d7ea6"),
    ("Cyclist", "cyclist_killed", "#e09f3e"),
    ("Motorist", "motorist_killed", "#6b8e5a"),
]
rows = []
for label, col, _ in groups:
    for row in annual[["year", col]].itertuples(index=False):
        rows.append({"year": int(row.year), "road_user_group": label, "people_killed": int(getattr(row, col))})
values2 = pd.DataFrame(rows)
values2.to_csv(f"{OUT}/values_2.csv", index=False)
fig, ax = plt.subplots(figsize=(9, 5.2))
bar_width = 0.24
offsets = [-bar_width, 0, bar_width]
for (label, col, color), offset in zip(groups, offsets):
    ax.bar(annual.year + offset, annual[col], label=label, color=color, width=bar_width)
ax.set(title="People killed by road-user group in NYC, 2013–2025",
       xlabel="Calendar year", ylabel="People killed")
ax.set_xticks(annual.year)
ax.tick_params(axis="x", rotation=45)
ax.legend(title="Road-user group", frameon=False, ncol=3, loc="upper right")
ax.grid(axis="y", alpha=0.25)
ax.set_axisbelow(True)
ax.text(0.01, 0.02, "NYC only; other-city comparison unavailable in this dataset.",
        transform=ax.transAxes, fontsize=9, color="#555555")
fig.tight_layout()
fig.savefig(f"{OUT}/option_2.png", dpi=160)
plt.close(fig)

# Option 3: count of crashes involving at least one death.
values3 = annual[["year", "fatal_crashes"]]
values3.to_csv(f"{OUT}/values_3.csv", index=False)
fig, ax = plt.subplots(figsize=(9, 5.2))
ax.bar(values3.year, values3.fatal_crashes, color="#8b4f67", width=0.72)
for row in (values3.iloc[0], values3.iloc[-1]):
    ax.annotate(str(int(row.fatal_crashes)), (row.year, row.fatal_crashes),
                xytext=(0, 5), textcoords="offset points", ha="center", fontweight="bold")
ax.set(title="NYC crashes involving at least one death, 2013–2025",
       xlabel="Calendar year", ylabel="Fatal crashes")
ax.set_xticks(values3.year)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.set_axisbelow(True)
ax.text(0.01, 0.02, "NYC only; other-city comparison unavailable in this dataset.",
        transform=ax.transAxes, fontsize=9, color="#555555")
fig.tight_layout()
fig.savefig(f"{OUT}/option_3.png", dpi=160)
plt.close(fig)

people_start = int(annual.iloc[0].persons_killed)
people_end = int(annual.iloc[-1].persons_killed)
fatal_crashes_start = int(annual.iloc[0].fatal_crashes)
fatal_crashes_end = int(annual.iloc[-1].fatal_crashes)
ped_start = int(annual.iloc[0].pedestrian_killed)
ped_end = int(annual.iloc[-1].pedestrian_killed)
cyclist_start = int(annual.iloc[0].cyclist_killed)
cyclist_end = int(annual.iloc[-1].cyclist_killed)
motorist_start = int(annual.iloc[0].motorist_killed)
motorist_end = int(annual.iloc[-1].motorist_killed)
people_change = (people_end / people_start - 1) * 100
fatal_crash_change = (fatal_crashes_end / fatal_crashes_start - 1) * 100

options = {
    "options": [
        {
            "id": 1,
            "metric": "People killed in reported NYC crashes",
            "denominator": "Annual total; not population- or exposure-adjusted",
            "grouping": "Calendar year, NYC total",
            "chart_type": "Line chart",
            "reason": "The annual death total is the most direct measure of the number of traffic deaths in the question.",
            "probability": 0.46,
            "answer": f"NYC recorded {people_start} people killed in 2013 and {people_end} in 2025 ({people_change:.1f}%); this dataset cannot establish whether the fall was faster than in other large US cities.",
            "interpretation": "This directly answers how the NYC annual count of people killed changed: the count was lower in 2025 than in 2013. Comparing a rate of decline with other cities is not possible because the file contains no other-city observations, and it also provides no population or travel-exposure denominator.",
        },
        {
            "id": 2,
            "metric": "People killed, split into pedestrian, cyclist, and motorist counts",
            "denominator": "Annual count within each road-user group; not population- or exposure-adjusted",
            "grouping": "Calendar year and road-user group, NYC",
            "chart_type": "Grouped bar chart",
            "reason": "Disaggregating the death total shows whether NYC's trend differs across the road users represented in the data.",
            "probability": 0.29,
            "answer": f"From 2013 to 2025, NYC pedestrian deaths fell from {ped_start} to {ped_end}, cyclist deaths rose from {cyclist_start} to {cyclist_end}, and motorist deaths fell from {motorist_start} to {motorist_end}; other-city comparisons are unavailable.",
            "interpretation": "This shows how NYC fatality counts changed within the reported pedestrian, cyclist, and motorist categories: pedestrian and motorist counts were lower in 2025, while cyclist deaths were higher. The group columns do not always sum to the total-deaths column, so this view compares each reported category separately; it still cannot show whether any category fell faster than in other large cities.",
        },
        {
            "id": 3,
            "metric": "Number of crashes with at least one person killed",
            "denominator": "Annual count of fatal crashes; not population- or exposure-adjusted",
            "grouping": "Calendar year, NYC total",
            "chart_type": "Bar chart",
            "reason": "Counting fatal crashes measures the frequency of lethal collisions rather than the number of people killed in them.",
            "probability": 0.25,
            "answer": f"NYC had {fatal_crashes_start} fatal crashes in 2013 and {fatal_crashes_end} in 2025 ({fatal_crash_change:.1f}%); this dataset cannot determine whether that fall was faster than in other large US cities.",
            "interpretation": "This answers how the annual number of NYC crashes involving at least one death changed, and that count was lower in 2025 than in 2013. Fatal-crash frequency can differ from the number of people killed, and the NYC-only file cannot establish how either measure changed relative to other cities.",
        },
    ]
}

with open(f"{OUT}/options.json", "w", encoding="utf-8") as f:
    json.dump(options, f, indent=2, ensure_ascii=False)
    f.write("\n")

print(annual.to_string(index=False))
print("\nWrote charts, values CSVs, and options.json")
