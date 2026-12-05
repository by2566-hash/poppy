import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
SOURCE = str(ROOT / "data" / "crashes.parquet").replace("'", "''")
START_YEAR = 2013
END_YEAR = 2025
BOROUGHS = ["BRONX", "MANHATTAN"]
LIMITATION = (
    "Not per-driver risk: no driver/travel exposure denominator; motorist casualties may include occupants other than drivers. "
    "Partial years 2012 and 2026 excluded."
)


def query(sql):
    con = duckdb.connect()
    con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{SOURCE}')")
    return con.execute(sql).df()


def save_values(frame, option):
    frame.to_csv(OUT / f"values_{option}.csv", index=False, float_format="%.8f")


def footer(fig):
    fig.text(0.5, 0.018, LIMITATION, ha="center", va="bottom", fontsize=8, wrap=True)


def option_1():
    df = query(f"""
        SELECT upper(trim(borough)) AS borough,
               count(*) AS denominator_crashes,
               sum(CASE WHEN number_of_motorist_injured > 0 OR number_of_motorist_killed > 0 THEN 1 ELSE 0 END) AS crashes_with_motorist_harm
        FROM crashes
        WHERE crash_date >= DATE '{START_YEAR}-01-01' AND crash_date < DATE '{END_YEAR + 1}-01-01'
          AND upper(trim(coalesce(borough, ''))) IN ('BRONX', 'MANHATTAN')
          AND number_of_motorist_injured IS NOT NULL AND number_of_motorist_killed IS NOT NULL
        GROUP BY 1
        ORDER BY borough
    """)
    df["value"] = df["crashes_with_motorist_harm"] / df["denominator_crashes"] * 100
    df["metric"] = "crashes with at least one motorist injury or death (%)"
    df["period"] = f"{START_YEAR}-{END_YEAR}"
    df["unit"] = "percent"
    df = df[["borough", "period", "crashes_with_motorist_harm", "denominator_crashes", "value", "unit", "metric"]]
    save_values(df, 1)

    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(["Bronx", "Manhattan"], df["value"], color=["#4c78a8", "#f58518"], width=0.58)
    ax.set_ylabel("Crashes with motorist injury or death (%)")
    ax.set_title("Share of crashes with recorded motorist harm\nBronx and Manhattan police-reported crashes, 2013–2025")
    ax.set_ylim(0, max(df["value"]) * 1.18)
    ax.grid(axis="y", alpha=0.25)
    ax.bar_label(bars, labels=[f"{v:.2f}%" for v in df["value"]], padding=4)
    footer(fig)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(OUT / "option_1.png", dpi=180)
    plt.close(fig)


def option_2():
    df = query(f"""
        SELECT upper(trim(borough)) AS borough,
               count(*) AS denominator_crashes,
               sum(number_of_motorist_killed) AS recorded_motorist_deaths
        FROM crashes
        WHERE crash_date >= DATE '{START_YEAR}-01-01' AND crash_date < DATE '{END_YEAR + 1}-01-01'
          AND upper(trim(coalesce(borough, ''))) IN ('BRONX', 'MANHATTAN')
          AND number_of_motorist_killed IS NOT NULL
        GROUP BY 1
        ORDER BY borough
    """)
    df["value"] = df["recorded_motorist_deaths"] / df["denominator_crashes"]
    df["metric"] = "recorded motorist deaths per police-reported crash"
    df["period"] = f"{START_YEAR}-{END_YEAR}"
    df["unit"] = "deaths per crash"
    df = df[["borough", "period", "recorded_motorist_deaths", "denominator_crashes", "value", "unit", "metric"]]
    save_values(df, 2)

    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(["Bronx", "Manhattan"], df["value"], color=["#4c78a8", "#f58518"], width=0.58)
    ax.set_ylabel("Recorded motorist deaths per crash")
    ax.set_title("Recorded motorist deaths per crash\nBronx and Manhattan police-reported crashes, 2013–2025")
    ax.set_ylim(0, max(df["value"]) * 1.18)
    ax.grid(axis="y", alpha=0.25)
    ax.bar_label(bars, labels=[f"{v:.6f}" for v in df["value"]], padding=4)
    footer(fig)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(OUT / "option_2.png", dpi=180)
    plt.close(fig)


def option_3():
    df = query(f"""
        SELECT year(crash_date) AS year,
               upper(trim(borough)) AS borough,
               count(*) AS denominator_crashes,
               sum(CASE WHEN number_of_motorist_injured > 0 OR number_of_motorist_killed > 0 THEN 1 ELSE 0 END) AS crashes_with_motorist_harm
        FROM crashes
        WHERE crash_date >= DATE '{START_YEAR}-01-01' AND crash_date < DATE '{END_YEAR + 1}-01-01'
          AND upper(trim(coalesce(borough, ''))) IN ('BRONX', 'MANHATTAN')
          AND number_of_motorist_injured IS NOT NULL AND number_of_motorist_killed IS NOT NULL
        GROUP BY 1, 2
        ORDER BY 1, borough
    """)
    df["value"] = df["crashes_with_motorist_harm"] / df["denominator_crashes"] * 100
    df["metric"] = "annual crashes with at least one motorist injury or death (%)"
    df["unit"] = "percent"
    df = df[["year", "borough", "crashes_with_motorist_harm", "denominator_crashes", "value", "unit", "metric"]]
    save_values(df, 3)

    fig, ax = plt.subplots(figsize=(10, 5.5))
    for borough, label, color in (("BRONX", "Bronx", "#4c78a8"), ("MANHATTAN", "Manhattan", "#f58518")):
        part = df[df.borough == borough]
        ax.plot(part.year, part.value, marker="o", markersize=3.5, linewidth=1.8, label=label, color=color)
    ax.set_xlabel("Calendar year")
    ax.set_ylabel("Crashes with motorist injury or death (%)")
    ax.set_title("Annual share of crashes with recorded motorist harm\nBronx and Manhattan police-reported crashes, 2013–2025")
    ax.set_ylim(0, df["value"].max() * 1.12)
    ax.set_xticks(list(range(START_YEAR, END_YEAR + 1, 2)))
    ax.grid(alpha=0.25)
    ax.legend(title="Borough")
    footer(fig)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(OUT / "option_3.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    option_1()
    option_2()
    option_3()
    print("Saved charts and values for options 1-3.")
