from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent
YEARS = "2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025"
BOROUGHS = ["BRONX", "MANHATTAN"]
COLORS = {"BRONX": "#d95f02", "MANHATTAN": "#1b6ca8"}


def make_frame(con, option_id):
    file = str(DATA).replace("'", "''")
    if option_id == 1:
        query = f"""
            SELECT year(crash_date) AS year, upper(trim(borough)) AS borough,
                   COUNT(*) AS crash_rows,
                   SUM(number_of_motorist_injured) AS motorist_injuries
            FROM read_parquet('{file}')
            WHERE year(crash_date) IN ({YEARS})
              AND upper(trim(borough)) IN ('BRONX', 'MANHATTAN')
            GROUP BY year(crash_date), upper(trim(borough))
            ORDER BY year, borough
        """
    elif option_id == 2:
        query = f"""
            SELECT year(crash_date) AS year, upper(trim(borough)) AS borough,
                   COUNT(*) AS crash_rows,
                   COUNT(*) FILTER (WHERE number_of_motorist_injured > 0) AS injury_crash_rows
            FROM read_parquet('{file}')
            WHERE year(crash_date) IN ({YEARS})
              AND upper(trim(borough)) IN ('BRONX', 'MANHATTAN')
            GROUP BY year(crash_date), upper(trim(borough))
            ORDER BY year, borough
        """
    elif option_id == 3:
        query = f"""
            SELECT year(crash_date) AS year, upper(trim(borough)) AS borough,
                   COUNT(*) AS crash_rows,
                   SUM(number_of_motorist_killed) AS motorist_deaths
            FROM read_parquet('{file}')
            WHERE year(crash_date) IN ({YEARS})
              AND upper(trim(borough)) IN ('BRONX', 'MANHATTAN')
            GROUP BY year(crash_date), upper(trim(borough))
            ORDER BY year, borough
        """
    elif option_id == 4:
        query = f"""
            SELECT year(crash_date) AS year, upper(trim(borough)) AS borough,
                   COUNT(*) AS crash_rows,
                   COUNT(*) FILTER (WHERE number_of_motorist_killed > 0) AS fatal_crash_rows
            FROM read_parquet('{file}')
            WHERE year(crash_date) IN ({YEARS})
              AND upper(trim(borough)) IN ('BRONX', 'MANHATTAN')
            GROUP BY year(crash_date), upper(trim(borough))
            ORDER BY year, borough
        """
    else:
        raise ValueError(option_id)
    return con.execute(query).fetchdf()


def draw(frame, option_id):
    if option_id == 1:
        metric, value_col, y_label = "Annual motorists injured", "motorist_injuries", "Recorded motorists injured (people)"
        title = "Annual motorist injuries in reported crashes — Bronx vs Manhattan"
    elif option_id == 2:
        metric, value_col, y_label = "Share of crashes with a motorist injured", "percent", "Crashes with a motorist injured (%)"
        title = "Share of reported crashes with a motorist injured — Bronx vs Manhattan"
    elif option_id == 3:
        metric, value_col, y_label = "Annual motorists killed", "motorist_deaths", "Recorded motorists killed (people)"
        title = "Annual motorist deaths in reported crashes — Bronx vs Manhattan"
    else:
        metric, value_col, y_label = "Share of crashes with a motorist killed", "percent", "Crashes with a motorist killed (%)"
        title = "Share of reported crashes with a motorist killed — Bronx vs Manhattan"

    if option_id == 2:
        frame["percent"] = 100 * frame["injury_crash_rows"] / frame["crash_rows"]
    elif option_id == 4:
        frame["percent"] = 100 * frame["fatal_crash_rows"] / frame["crash_rows"]
    frame.to_csv(OUT / f"values_{option_id}.csv", index=False, float_format="%.6f")

    fig, ax = plt.subplots(figsize=(10, 5.7))
    for borough in BOROUGHS:
        part = frame[frame.borough == borough]
        ax.plot(part.year, part[value_col], marker="o", markersize=4, linewidth=2,
                label=borough.title(), color=COLORS[borough])
    ax.set_title(title, fontsize=14, weight="bold", loc="left", pad=20)
    ax.text(0, 1.025, "2013–2025, complete years; borough-assigned NYC police-reported crashes",
            transform=ax.transAxes, fontsize=9, color="#444444")
    ax.text(0, -0.20,
            "Limitation: no driver/trip/mileage exposure; ‘motorist’ is not driver-specific. Unknown-borough rows excluded.",
            transform=ax.transAxes, fontsize=8.5, color="#444444")
    ax.set_xlabel("Crash year")
    ax.set_ylabel(y_label)
    ax.set_xticks(list(range(2013, 2026, 2)))
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False, ncol=2, loc="upper right")
    fig.tight_layout()
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    con = duckdb.connect()
    for option_id in (1, 2, 3, 4):
        draw(make_frame(con, option_id), option_id)
    con.close()


if __name__ == "__main__":
    main()
