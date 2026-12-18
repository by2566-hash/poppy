import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
SOURCE = str(ROOT / "data" / "crashes.parquet")
YEARS = list(range(2013, 2026))
YEAR_SQL = ",".join(map(str, YEARS))
PERIODS = ["Year-end holiday dates", "Non-holiday dates"]

con = duckdb.connect()

# Option 1: the only source column used is crash_date. Rates pool complete years.
frequency = con.execute(
    f"""
    SELECT
      count(*) FILTER (
        WHERE strftime(crash_date, '%m-%d') BETWEEN '12-24' AND '12-31'
           OR strftime(crash_date, '%m-%d') = '01-01'
      ) AS holiday_crashes,
      count(*) FILTER (
        WHERE NOT (strftime(crash_date, '%m-%d') BETWEEN '12-24' AND '12-31'
                   OR strftime(crash_date, '%m-%d') = '01-01')
      ) AS nonholiday_crashes
    FROM read_parquet('{SOURCE}')
    WHERE year(crash_date) IN ({YEAR_SQL})
    """
).fetchone()
days_by_year = con.execute(
    f"""
    SELECT year(crash_date) AS yr, count(DISTINCT crash_date) AS observed_dates
    FROM read_parquet('{SOURCE}')
    WHERE year(crash_date) IN ({YEAR_SQL})
    GROUP BY yr ORDER BY yr
    """
).fetchall()
total_days = sum(366 if y in (2016, 2020, 2024) else 365 for y in YEARS)
holiday_days = 9 * len(YEARS)
frequency_rows = [
    (PERIODS[0], frequency[0], holiday_days, frequency[0] / holiday_days),
    (PERIODS[1], frequency[1], total_days - holiday_days, frequency[1] / (total_days - holiday_days)),
]
with (OUT / "values_1.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["period", "reported_crashes", "calendar_days", "crashes_per_calendar_day"])
    writer.writerows(frequency_rows)

fig, ax = plt.subplots(figsize=(8.8, 5.4))
bars = ax.bar([r[0] for r in frequency_rows], [r[3] for r in frequency_rows], color=["#d97706", "#416788"], width=0.58)
ax.set_ylabel("Police-reported crashes per calendar day")
ax.set_title("Reported NYC motor-vehicle crashes per calendar day, 2013–2025", pad=30, fontsize=14, weight="bold")
ax.text(0.5, 1.015, "Year-end dates: Dec 24–Jan 1; 13 complete calendar years", transform=ax.transAxes, ha="center", va="bottom", fontsize=9)
ax.text(0.5, -0.19, "Limitation: reported-crash frequency is not risk per trip; traffic exposure is unavailable.", transform=ax.transAxes, ha="center", fontsize=9)
ax.bar_label(bars, labels=[f"{r[3]:.1f}\n{r[1]:,} crashes / {r[2]:,} days" for r in frequency_rows], padding=4, fontsize=9)
ax.set_ylim(0, max(r[3] for r in frequency_rows) * 1.28)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

# Option 2: restrict this query to the date and two person outcome fields in the plan.
severity = con.execute(
    f"""
    SELECT
      count(*) FILTER (
        WHERE strftime(crash_date, '%m-%d') BETWEEN '12-24' AND '12-31'
           OR strftime(crash_date, '%m-%d') = '01-01'
      ) AS holiday_known_crashes,
      count(*) FILTER (
        WHERE NOT (strftime(crash_date, '%m-%d') BETWEEN '12-24' AND '12-31'
                   OR strftime(crash_date, '%m-%d') = '01-01')
      ) AS nonholiday_known_crashes,
      count(*) FILTER (
        WHERE (strftime(crash_date, '%m-%d') BETWEEN '12-24' AND '12-31'
               OR strftime(crash_date, '%m-%d') = '01-01')
          AND (number_of_persons_injured > 0 OR number_of_persons_killed > 0)
      ) AS holiday_harm_crashes,
      count(*) FILTER (
        WHERE NOT (strftime(crash_date, '%m-%d') BETWEEN '12-24' AND '12-31'
                   OR strftime(crash_date, '%m-%d') = '01-01')
          AND (number_of_persons_injured > 0 OR number_of_persons_killed > 0)
      ) AS nonholiday_harm_crashes
    FROM read_parquet('{SOURCE}')
    WHERE year(crash_date) IN ({YEAR_SQL})
      AND number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
    """
).fetchone()
severity_rows = [
    (PERIODS[0], severity[2], severity[0], severity[2] / severity[0] * 100),
    (PERIODS[1], severity[3], severity[1], severity[3] / severity[1] * 100),
]
with (OUT / "values_2.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["period", "crashes_with_injury_or_death", "crashes_with_both_outcomes_known", "share_percent"])
    writer.writerows(severity_rows)

fig, ax = plt.subplots(figsize=(8.8, 5.4))
bars = ax.bar([r[0] for r in severity_rows], [r[3] for r in severity_rows], color=["#d97706", "#416788"], width=0.58)
ax.set_ylabel("Crashes involving injury or death (%)")
ax.set_title("Injury or death involvement among reported NYC crashes, 2013–2025", pad=30, fontsize=14, weight="bold")
ax.text(0.5, 1.015, "Involvement = at least one person injured OR killed; 13 complete years", transform=ax.transAxes, ha="center", va="bottom", fontsize=9)
ax.text(0.5, -0.19, "Limitation: conditional on a reported crash; excludes 42 unknown outcomes and lacks traffic exposure.", transform=ax.transAxes, ha="center", fontsize=9)
ax.bar_label(bars, labels=[f"{r[3]:.2f}%\n{r[1]:,} / {r[2]:,} crashes" for r in severity_rows], padding=4, fontsize=9)
ax.set_ylim(0, max(r[3] for r in severity_rows) * 1.28)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
