import duckdb
import matplotlib.pyplot as plt
import pandas as pd

con = duckdb.connect()
values = con.execute("""
    SELECT
        extract(isodow FROM crash_date)::INTEGER AS weekday_number,
        count(*) AS all_reported_crashes,
        count(*) FILTER (WHERE number_of_persons_injured >= 1) AS crashes_with_at_least_one_injured
    FROM read_parquet('data/crashes.parquet')
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY weekday_number
    ORDER BY weekday_number
""").df()

weekday_names = {
    1: "Monday", 2: "Tuesday", 3: "Wednesday", 4: "Thursday",
    5: "Friday", 6: "Saturday", 7: "Sunday",
}
values["weekday"] = values["weekday_number"].map(weekday_names)
values["percent_crashes_with_injury"] = (
    100 * values["crashes_with_at_least_one_injured"] / values["all_reported_crashes"]
)
values = values[[
    "weekday_number", "weekday", "all_reported_crashes",
    "crashes_with_at_least_one_injured", "percent_crashes_with_injury",
]]
values.to_csv("out/values_1.csv", index=False, float_format="%.6f")

fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.bar(values["weekday"], values["percent_crashes_with_injury"], color="#3977a8")
ax.bar_label(bars, fmt="%.1f%%", padding=3, fontsize=9)
ax.set_ylabel("Crashes with ≥1 person injured (% of all reported crashes)")
ax.set_xlabel("Day of week of crash date")
ax.set_title("NYC police-reported crashes with ≥1 person injured, 2013–2025\nby weekday (% of all reported crashes that weekday)")
fig.text(
    0.5, 0.015,
    "Limitation: 18 crashes have missing injury counts; retained in denominators, not counted in numerators.",
    ha="center", fontsize=9,
)
ax.set_ylim(0, values["percent_crashes_with_injury"].max() * 1.16)
ax.grid(axis="y", alpha=0.25)
ax.set_axisbelow(True)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig("out/option_1.png", dpi=180, bbox_inches="tight")
