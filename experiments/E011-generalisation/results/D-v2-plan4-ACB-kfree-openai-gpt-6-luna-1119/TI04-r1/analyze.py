"""Compute final-plan yearly measures and render the requested charts."""

from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = str(ROOT / "data" / "crashes.parquet")
OUT = Path(__file__).resolve().parent


def load_yearly(sql):
    return duckdb.sql(sql.replace("{data}", DATA)).df()


def style_axis(ax, years):
    ax.set_xticks(years)
    ax.set_xticklabels(years, rotation=45)
    ax.axvline(2014, color="#555555", linestyle="--", linewidth=1.2)
    ax.text(2014.08, 0.97, "Vision Zero launched", transform=ax.get_xaxis_transform(),
            va="top", ha="left", fontsize=9, color="#444444")
    ax.grid(axis="y", color="#dddddd", linewidth=0.7)
    ax.spines[["top", "right"]].set_visible(False)


years = list(range(2013, 2026))

# Final plan 1: annual sum of available reported person-fatality counts.
people = load_yearly("""
    SELECT year(crash_date)::INTEGER AS year,
           sum(number_of_persons_killed)::BIGINT AS reported_people_killed
    FROM read_parquet('{data}')
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year
    ORDER BY year
""")
people.to_csv(OUT / "values_1.csv", index=False)
fig, ax = plt.subplots(figsize=(10, 5.6))
ax.plot(people["year"], people["reported_people_killed"], marker="o", color="#176b87", linewidth=2.4)
ax.set_title("Reported people killed in NYC motor-vehicle crashes, 2013–2025", loc="left", fontsize=13, weight="bold", pad=32)
ax.text(0, 1.025,
        "Annual sum of number_of_persons_killed across police-reported crash rows | observed deaths, not lives saved",
        transform=ax.transAxes, fontsize=9.5, color="#444444", va="bottom")
ax.set_xlabel("Crash year (2013 is pre-launch; dashed line marks 2014 launch)")
ax.set_ylabel("Reported people killed")
ax.set_ylim(bottom=0)
style_axis(ax, years)
fig.text(0.01, 0.01,
         "Limitation: no counterfactual identifies Vision Zero's causal effect; 36 crash rows have missing death counts and are omitted from the sum.",
         fontsize=8.5, color="#444444")
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

# Final plan 2: annual count of crash rows with at least one reported death.
fatal = load_yearly("""
    SELECT year(crash_date)::INTEGER AS year,
           count(*)::BIGINT AS fatal_crashes
    FROM read_parquet('{data}')
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
      AND number_of_persons_killed > 0
    GROUP BY year
    ORDER BY year
""")
fatal.to_csv(OUT / "values_2.csv", index=False)
fig, ax = plt.subplots(figsize=(10, 5.6))
ax.plot(fatal["year"], fatal["fatal_crashes"], marker="o", color="#b24b36", linewidth=2.4)
ax.set_title("Police-reported NYC crashes with a death, 2013–2025", loc="left", fontsize=13, weight="bold", pad=32)
ax.text(0, 1.025,
        "Annual count of crash rows with number_of_persons_killed > 0 | crashes, not people or lives saved",
        transform=ax.transAxes, fontsize=9.5, color="#444444", va="bottom")
ax.set_xlabel("Crash year (2013 is pre-launch; dashed line marks 2014 launch)")
ax.set_ylabel("Fatal-crash rows")
ax.set_ylim(bottom=0)
style_axis(ax, years)
fig.text(0.01, 0.01,
         "Limitation: no counterfactual identifies Vision Zero's causal effect; 36 rows with missing death counts cannot be classified and are excluded.",
         fontsize=8.5, color="#444444")
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
