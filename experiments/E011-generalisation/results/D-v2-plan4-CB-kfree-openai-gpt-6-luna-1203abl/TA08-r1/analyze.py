from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
YEARS = range(2013, 2026)
SEASONS = ["Winter", "Spring", "Summer", "Fall"]

con = duckdb.connect()
path = str(DATA).replace("'", "''")
crashes = con.execute(
    f"""
    SELECT crash_date,
           number_of_persons_injured,
           number_of_persons_killed
    FROM read_parquet('{path}')
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    """
).df()
crashes["year"] = pd.to_datetime(crashes["crash_date"]).dt.year
months = pd.to_datetime(crashes["crash_date"]).dt.month
crashes["season"] = months.map(
    lambda m: "Winter" if m in (12, 1, 2) else "Spring" if m in (3, 4, 5) else "Summer" if m in (6, 7, 8) else "Fall"
)


def save_bar(frame, value_col, title, footnote, ylabel, filename):
    fig, ax = plt.subplots(figsize=(9, 5.5))
    vals = frame[value_col].to_list()
    bars = ax.bar(SEASONS, vals, color=["#7a9cc6", "#79b77a", "#e6a340", "#bd7caa"])
    ax.set_title(title, fontsize=14, pad=15)
    ax.set_ylabel(ylabel)
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)
    for bar, value in zip(bars, vals):
        label = f"{value:,.1f}" if abs(value) >= 100 else f"{value:.2f}%"
        ax.annotate(label, (bar.get_x() + bar.get_width() / 2, bar.get_height()), xytext=(0, 4),
                    textcoords="offset points", ha="center", va="bottom", fontsize=9)
    fig.text(0.01, 0.015, footnote, ha="left", va="bottom", fontsize=8, wrap=True)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(OUT / filename, dpi=180, bbox_inches="tight")
    plt.close(fig)


# Option 1: average annual crash counts; each seasonal annual count has equal weight.
counts = crashes.groupby(["year", "season"], observed=False).size().rename("crashes").reset_index()
o1 = counts.groupby("season")["crashes"].agg(["sum", "mean"]).reindex(SEASONS)
o1 = o1.rename(columns={"sum": "crashes_2013_2025", "mean": "average_annual_crashes"}).reset_index()
o1["years_in_average"] = len(YEARS)
o1.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")
save_bar(
    o1,
    "average_annual_crashes",
    "Average annual police-reported crash count by season\nNYC motor vehicle crashes, complete years 2013-2025",
    "Counts are police-reported crashes, not exposure-adjusted risk; partial 2012 and 2026 are excluded.",
    "Average crashes per year",
    "option_1.png",
)

# Options 2 and 3 use complete person injury/death fields.
complete = crashes.dropna(subset=["number_of_persons_injured", "number_of_persons_killed"]).copy()
complete["reported_victims"] = complete["number_of_persons_injured"] + complete["number_of_persons_killed"]
harm = complete.groupby(["year", "season"], observed=False)["reported_victims"].sum().rename("reported_victims").reset_index()
o2 = harm.groupby("season")["reported_victims"].agg(["sum", "mean"]).reindex(SEASONS)
o2 = o2.rename(columns={"sum": "reported_victims_2013_2025", "mean": "average_annual_reported_victims"}).reset_index()
o2["years_in_average"] = len(YEARS)
o2.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")
save_bar(
    o2,
    "average_annual_reported_victims",
    "Average annual reported people injured or killed by season\nNYC police-reported crashes with complete outcome fields, 2013-2025",
    "Complete injury/death fields only (42 crashes excluded); reported victim totals are not exposure-adjusted; partial years excluded.",
    "Average reported victims per year",
    "option_2.png",
)

# Option 3: pooled share of complete-outcome crashes with any reported victim.
complete["injury_or_fatality_crash"] = (
    (complete["number_of_persons_injured"] > 0) | (complete["number_of_persons_killed"] > 0)
)
o3 = complete.groupby("season", observed=False).agg(
    crashes_with_injury_or_fatality=("injury_or_fatality_crash", "sum"),
    complete_outcome_crashes=("injury_or_fatality_crash", "size"),
).reindex(SEASONS).reset_index()
o3["share_percent"] = 100 * o3["crashes_with_injury_or_fatality"] / o3["complete_outcome_crashes"]
o3.to_csv(OUT / "values_3.csv", index=False, float_format="%.6f")
save_bar(
    o3,
    "share_percent",
    "Share of crashes with a reported injury or death by season\nNYC police-reported crashes with complete outcome fields, 2013-2025",
    "A crash qualifies if either person count is above zero; 42 crashes with missing outcome fields and partial years are excluded. This is not exposure-adjusted risk.",
    "Crashes with injury or death (%)",
    "option_3.png",
)
