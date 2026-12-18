from datetime import date, timedelta
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
DATA = str(ROOT / "data" / "crashes.parquet")
YEARS = list(range(2013, 2026))
LABELS = ["Year-end holiday dates", "All other dates"]

con = duckdb.connect()
holiday_sql = "(EXTRACT(month FROM crash_date) = 12 AND EXTRACT(day FROM crash_date) BETWEEN 24 AND 31) OR (EXTRACT(month FROM crash_date) = 1 AND EXTRACT(day FROM crash_date) = 1)"
year_sql = "EXTRACT(year FROM crash_date) BETWEEN 2013 AND 2025"

crashes = con.execute(f"""
    SELECT CASE WHEN {holiday_sql} THEN '{LABELS[0]}' ELSE '{LABELS[1]}' END AS date_group,
           COUNT(*)::BIGINT AS crash_count
    FROM read_parquet('{DATA}')
    WHERE crash_date IS NOT NULL AND {year_sql}
    GROUP BY date_group
""").df().set_index("date_group")

casualties = con.execute(f"""
    SELECT CASE WHEN {holiday_sql} THEN '{LABELS[0]}' ELSE '{LABELS[1]}' END AS date_group,
           COUNT(*)::BIGINT AS complete_outcome_crashes,
           SUM(number_of_persons_injured + number_of_persons_killed)::BIGINT AS injured_plus_killed
    FROM read_parquet('{DATA}')
    WHERE crash_date IS NOT NULL AND {year_sql}
      AND number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
    GROUP BY date_group
""").df().set_index("date_group")

day_counts = dict.fromkeys(LABELS, 0)
for year in YEARS:
    current = date(year, 1, 1)
    end = date(year, 12, 31)
    while current <= end:
        is_holiday = (current.month == 12 and current.day >= 24) or (current.month == 1 and current.day == 1)
        day_counts[LABELS[0] if is_holiday else LABELS[1]] += 1
        current += timedelta(days=1)

values1 = pd.DataFrame({
    "date_group": LABELS,
    "crash_count": [int(crashes.loc[label, "crash_count"]) for label in LABELS],
    "calendar_days": [day_counts[label] for label in LABELS],
})
values1["crashes_per_calendar_day"] = values1["crash_count"] / values1["calendar_days"]
values1.to_csv(OUT / "values_1.csv", index=False)

values2 = pd.DataFrame({
    "date_group": LABELS,
    "complete_outcome_crashes": [int(casualties.loc[label, "complete_outcome_crashes"]) for label in LABELS],
    "injured_plus_killed_people": [int(casualties.loc[label, "injured_plus_killed"]) for label in LABELS],
})
values2["injured_plus_killed_per_crash"] = values2["injured_plus_killed_people"] / values2["complete_outcome_crashes"]
values2.to_csv(OUT / "values_2.csv", index=False)

def bar_chart(values, measure, ylabel, title, subtitle, path, decimals=2):
    fig, ax = plt.subplots(figsize=(8.2, 5.1))
    bars = ax.bar(values["date_group"], values[measure], color=["#b34b3f", "#627d98"], width=0.58)
    ax.set_ylabel(ylabel)
    ax.set_title(title, loc="left", fontsize=14, pad=26)
    ax.text(0, 1.015, subtitle, transform=ax.transAxes, fontsize=9, color="#555555", va="bottom")
    ax.bar_label(bars, fmt=f"%.{decimals}f", padding=4, fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.22)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(path, dpi=170, bbox_inches="tight")
    plt.close(fig)

bar_chart(
    values1,
    "crashes_per_calendar_day",
    "Police-reported crashes per calendar day",
    "Recorded NYC crashes per calendar day\n(all police-reported crashes, 2013–2025)",
    "Holiday-date proxy: Dec 24–31 plus Jan 1; no traffic-volume adjustment.",
    OUT / "option_1.png",
    2,
)
bar_chart(
    values2,
    "injured_plus_killed_per_crash",
    "Injured plus killed people per crash",
    "Recorded casualty burden per crash\n(crashes with complete overall injury/death counts, 2013–2025)",
    "Holiday-date proxy: Dec 24–31 plus Jan 1; no traffic-volume adjustment; 42 missing-count crashes excluded.",
    OUT / "option_2.png",
    3,
)

print(values1.to_string(index=False))
print(values2.to_string(index=False))
