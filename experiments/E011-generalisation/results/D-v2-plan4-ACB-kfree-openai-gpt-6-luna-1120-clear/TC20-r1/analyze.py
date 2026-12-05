import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"

con = duckdb.connect()
query = """
    SELECT
      EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
      COUNT(*) FILTER (WHERE number_of_persons_killed = 1) AS exactly_one_person_killed,
      COUNT(*) FILTER (WHERE number_of_persons_killed >= 2) AS two_or_more_people_killed
    FROM read_parquet(?)
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
      AND number_of_persons_killed >= 1
    GROUP BY 1
    ORDER BY 1
"""
annual = con.execute(query, [str(DATA)]).df()
annual["year"] = annual["year"].astype(int)

# Framing 1: total counts over the full requested period, grouped by death count.
overall = pd.DataFrame(
    {
        "fatal_crash_group": ["Exactly one person killed", "Two or more people killed"],
        "crashes": [
            int(annual["exactly_one_person_killed"].sum()),
            int(annual["two_or_more_people_killed"].sum()),
        ],
    }
)
overall.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(9, 4.8))
bars = ax.barh(overall["fatal_crash_group"], overall["crashes"], color=["#2878B5", "#E07A32"])
ax.invert_yaxis()
ax.set_xlabel("Number of crashes (one row per crash)")
ax.set_title("Fatal NYC Police-Reported Crashes by People Killed, 2013–2025", pad=25)
ax.text(
    0.0,
    1.015,
    "Valid recorded deaths; excludes 36 rows with missing death count. Full-year min/max dates; internal gaps not checked.",
    transform=ax.transAxes,
    ha="left",
    va="bottom",
    fontsize=9,
)
ax.bar_label(bars, fmt="{:,.0f}", padding=5)
ax.spines[["top", "right", "left"]].set_visible(False)
ax.grid(axis="x", alpha=0.22)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

# Framing 2: annual counts, grouped by year and fatal-crash death count.
annual.to_csv(OUT / "values_2.csv", index=False)
fig, ax = plt.subplots(figsize=(11, 5.6))
x = list(range(len(annual)))
width = 0.38
bars_one = ax.bar(
    [v - width / 2 for v in x],
    annual["exactly_one_person_killed"],
    width,
    label="Exactly one person killed",
    color="#2878B5",
)
bars_multiple = ax.bar(
    [v + width / 2 for v in x],
    annual["two_or_more_people_killed"],
    width,
    label="Two or more people killed",
    color="#E07A32",
)
ax.set_xticks(x, annual["year"].astype(str))
ax.set_xlabel("Crash year")
ax.set_ylabel("Number of crashes (one row per crash)")
ax.set_title("Annual Fatal NYC Police-Reported Crashes by People Killed, 2013–2025", pad=25)
ax.text(
    0.0,
    1.015,
    "Valid recorded deaths; excludes 36 rows with missing death count. Full-year min/max dates; internal gaps not checked.",
    transform=ax.transAxes,
    ha="left",
    va="bottom",
    fontsize=9,
)
ax.legend(frameon=False, ncols=2, loc="upper right")
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", alpha=0.22)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
