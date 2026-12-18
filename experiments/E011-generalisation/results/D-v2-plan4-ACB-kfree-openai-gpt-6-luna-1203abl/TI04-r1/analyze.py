from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
con = duckdb.connect()


def annual(years):
    years_sql = ", ".join(str(y) for y in years)
    return con.execute(
        f"""
        SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
               SUM(number_of_persons_killed)::BIGINT AS reported_persons_killed,
               COUNT(*)::BIGINT AS crash_rows
        FROM read_parquet(?)
        WHERE EXTRACT(YEAR FROM crash_date) IN ({years_sql})
        GROUP BY year
        ORDER BY year
        """,
        [str(DATA)],
    ).df()


def write_values(frame, path):
    frame.to_csv(path, index=False)


def plot_annual_count(frame, path, title, note):
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.plot(frame["year"], frame["reported_persons_killed"], marker="o", linewidth=2)
    ax.set_title(title, fontsize=14, pad=18)
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Reported persons killed")
    ax.set_xticks(frame["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    fig.text(0.5, 0.015, note, ha="center", fontsize=9, wrap=True)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_endpoints(frame, path, title, note):
    fig, ax = plt.subplots(figsize=(8, 5.5))
    bars = ax.bar(frame["year"].astype(str), frame["reported_persons_killed"], color=["#6B8EAD", "#C65353"])
    ax.bar_label(bars, fmt="{:,.0f}", padding=4)
    ax.set_title(title, fontsize=14, pad=18)
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Reported persons killed")
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)
    fig.text(0.5, 0.015, note, ha="center", fontsize=9, wrap=True)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


# Option 1: annual count after the Vision Zero launch.
years = list(range(2014, 2026))
annual_1 = annual(years)
write_values(annual_1, OUT / "values_1.csv")
plot_annual_count(
    annual_1,
    OUT / "option_1.png",
    "Annual reported persons killed | NYC police-reported crashes, 2014–2025",
    "Descriptive crash records; no counterfactual to attribute lives saved to Vision Zero.",
)

# Option 2: endpoint comparison around the launch period.
annual_2 = annual([2013, 2025])
write_values(annual_2, OUT / "values_2.csv")
plot_endpoints(
    annual_2,
    OUT / "option_2.png",
    "Observed reported persons killed: 2013 vs 2025 | NYC police-reported motor vehicle crashes",
    "Endpoint difference is descriptive, not a causal estimate of lives saved by Vision Zero.",
)

# Option 3: normalize known reported deaths by total reported crash rows.
annual_3 = annual(years)
annual_3["reported_persons_killed_per_1000_crashes"] = (
    1000 * annual_3["reported_persons_killed"] / annual_3["crash_rows"]
)
write_values(annual_3, OUT / "values_3.csv")

fig, ax = plt.subplots(figsize=(11, 6))
ax.plot(annual_3["year"], annual_3["reported_persons_killed_per_1000_crashes"], marker="o", linewidth=2)
ax.set_title("Reported persons killed per 1,000 police-reported NYC motor vehicle crashes | 2014–2025", fontsize=14, pad=18)
ax.set_xlabel("Crash year")
ax.set_ylabel("Reported persons killed per 1,000 police-reported crashes")
ax.set_xticks(annual_3["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(
    0.5,
    0.015,
    "Descriptive rate, not lives saved; denominator is police-reported crash rows and changed substantially in 2020.",
    ha="center",
    fontsize=9,
    wrap=True,
)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_3.png", dpi=180, bbox_inches="tight")
plt.close(fig)

con.close()
