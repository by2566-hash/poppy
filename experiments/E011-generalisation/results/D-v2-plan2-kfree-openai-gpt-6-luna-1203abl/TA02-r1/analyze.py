from datetime import date, timedelta
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
START = date(2013, 1, 1)
END = date(2025, 12, 31)

path = str(DATA).replace("'", "''")
con = duckdb.connect()
rows = con.execute(
    f"""
    SELECT
      CASE WHEN dayofweek(crash_date) IN (0, 6) THEN 'Weekend' ELSE 'Weekday' END AS day_type,
      count(*) FILTER (WHERE number_of_persons_injured > 0 OR number_of_persons_killed > 0) AS serious_crashes,
      count(*) AS eligible_crashes
    FROM read_parquet('{path}')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date <= DATE '2025-12-31'
      AND number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
    GROUP BY day_type
    """
).fetchdf()
con.close()

calendar_days = {"Weekend": 0, "Weekday": 0}
current = START
while current <= END:
    calendar_days["Weekend" if current.weekday() >= 5 else "Weekday"] += 1
    current += timedelta(days=1)

values = rows.set_index("day_type").reindex(["Weekday", "Weekend"]).reset_index()
values["calendar_days"] = values["day_type"].map(calendar_days).astype(int)
values["serious_crashes_per_calendar_day"] = values["serious_crashes"] / values["calendar_days"]
values["serious_crash_share"] = values["serious_crashes"] / values["eligible_crashes"]
values["serious_crash_share_percent"] = values["serious_crash_share"] * 100

option1 = values[["day_type", "serious_crashes", "calendar_days", "serious_crashes_per_calendar_day"]].copy()
option1.to_csv(OUT / "values_1.csv", index=False, float_format="%.8f")
fig, ax = plt.subplots(figsize=(7.6, 5.2))
bars = ax.bar(option1["day_type"], option1["serious_crashes_per_calendar_day"], color=["#5470A8", "#D47B47"], width=0.58)
ax.bar_label(bars, labels=[f"{value:.2f}" for value in option1["serious_crashes_per_calendar_day"]], padding=5, fontsize=11)
ax.set_ylabel("Serious crashes per calendar day")
ax.set_title("Mean serious police-reported NYC crashes per calendar day\n(2013–2025)", fontsize=14, pad=16)
ax.text(0.5, 1.005, "Serious = at least one person injured or killed; not adjusted for traffic exposure.", transform=ax.transAxes, ha="center", va="bottom", fontsize=9, color="#444444")
ax.spines[["top", "right"]].set_visible(False)
ax.set_ylim(0, max(option1["serious_crashes_per_calendar_day"]) * 1.16)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

option2 = values[["day_type", "serious_crashes", "eligible_crashes", "serious_crash_share", "serious_crash_share_percent"]].copy()
option2.to_csv(OUT / "values_2.csv", index=False, float_format="%.8f")
fig, ax = plt.subplots(figsize=(7.6, 5.2))
heights = option2["serious_crash_share_percent"]
bars = ax.bar(option2["day_type"], heights, color=["#5470A8", "#D47B47"], width=0.58)
ax.bar_label(bars, labels=[f"{value:.2f}%" for value in heights], padding=5, fontsize=11)
ax.set_ylabel("Serious crashes as a share of eligible reported crashes")
ax.set_title("Share of police-reported NYC crashes classified as serious\n(2013–2025)", fontsize=14, pad=16)
ax.text(0.5, 1.005, "Serious = at least one person injured or killed; conditional on a reported crash, not traffic exposure.", transform=ax.transAxes, ha="center", va="bottom", fontsize=9, color="#444444")
ax.spines[["top", "right"]].set_visible(False)
ax.set_ylim(0, max(heights) * 1.16)
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
