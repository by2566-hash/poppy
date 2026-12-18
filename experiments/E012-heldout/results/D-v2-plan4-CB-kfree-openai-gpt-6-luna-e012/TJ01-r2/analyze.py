import csv
import json
from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


OUT = Path(__file__).resolve().parent
DATA = OUT.parent / "data" / "crashes.parquet"
con = duckdb.connect()
con.read_parquet(str(DATA)).create_view("crashes")


def read_plan(option_id):
    with (OUT / f"plan_{option_id}.json").open() as f:
        return json.load(f)["final_plan"]


scope = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
rows_1 = con.execute(
    f"""SELECT year(crash_date) AS year, count(*) AS crash_rows,
               sum(number_of_pedestrians_killed) AS pedestrian_deaths
        FROM crashes WHERE {scope} GROUP BY year ORDER BY year"""
).fetchall()
rows_2 = con.execute(
    f"""SELECT year(crash_date) AS year, count(*) AS crash_rows,
               sum(number_of_pedestrians_killed) AS pedestrian_deaths,
               sum(number_of_pedestrians_injured) AS pedestrian_injuries
        FROM crashes WHERE {scope} GROUP BY year ORDER BY year"""
).fetchall()
rows_3 = con.execute(
    f"""SELECT year(crash_date) AS year, count(*) AS complete_death_rows,
               sum(number_of_pedestrians_killed) AS pedestrian_deaths,
               sum(number_of_persons_killed) AS all_person_deaths
        FROM crashes
        WHERE {scope}
          AND number_of_pedestrians_killed IS NOT NULL
          AND number_of_persons_killed IS NOT NULL
        GROUP BY year ORDER BY year"""
).fetchall()
con.close()


def save_values(option_id, fieldnames, records):
    with (OUT / f"values_{option_id}.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)


def draw(option_id, years, values, title, subtitle, ylabel, percent=False):
    plan = read_plan(option_id)
    fig, ax = plt.subplots(figsize=(10, 5.6))
    ax.plot(years, values, marker="o", linewidth=2.1, markersize=5, color="#176B87")
    ax.set_title(title, fontsize=14, weight="bold", pad=34)
    ax.text(0.5, 1.015, subtitle, transform=ax.transAxes, ha="center", va="bottom", fontsize=9)
    ax.set_xlabel("Crash year")
    ax.set_ylabel(ylabel)
    ax.set_xticks(years)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.28)
    ax.spines[["top", "right"]].set_visible(False)
    if percent:
        ax.set_ylim(bottom=0)
    fig.tight_layout()
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


records_1 = [
    {"year": y, "crash_rows": n, "pedestrian_deaths": deaths}
    for y, n, deaths in rows_1
]
save_values(1, ["year", "crash_rows", "pedestrian_deaths"], records_1)
draw(
    1,
    [r["year"] for r in records_1],
    [r["pedestrian_deaths"] for r in records_1],
    "NYC pedestrian deaths per year in reported crashes, 2013–2025",
    "All dated crash rows; age-specific death likelihood cannot be measured (age is not recorded)",
    "Recorded pedestrian deaths",
)

records_2 = []
for y, n, deaths, injuries in rows_2:
    casualties = deaths + injuries
    records_2.append(
        {
            "year": y,
            "crash_rows": n,
            "pedestrian_deaths": deaths,
            "pedestrian_injuries": injuries,
            "pedestrian_casualties": casualties,
            "fatality_share_pct": 100 * deaths / casualties if casualties else 0,
        }
    )
save_values(
    2,
    ["year", "crash_rows", "pedestrian_deaths", "pedestrian_injuries", "pedestrian_casualties", "fatality_share_pct"],
    records_2,
)
draw(
    2,
    [r["year"] for r in records_2],
    [r["fatality_share_pct"] for r in records_2],
    "Fatality share among reported pedestrian casualties by year, NYC crashes, 2013–2025",
    "Deaths ÷ (deaths + injuries); not age-specific risk or risk among all pedestrians",
    "Pedestrian casualties that were fatal (%)",
    percent=True,
)

records_3 = []
for y, n, ped_deaths, all_deaths in rows_3:
    records_3.append(
        {
            "year": y,
            "complete_death_rows": n,
            "pedestrian_deaths": ped_deaths,
            "all_person_deaths": all_deaths,
            "pedestrian_share_of_deaths_pct": 100 * ped_deaths / all_deaths if all_deaths else 0,
        }
    )
save_values(
    3,
    ["year", "complete_death_rows", "pedestrian_deaths", "all_person_deaths", "pedestrian_share_of_deaths_pct"],
    records_3,
)
draw(
    3,
    [r["year"] for r in records_3],
    [r["pedestrian_share_of_deaths_pct"] for r in records_3],
    "Pedestrian share of reported crash deaths, NYC, 2013–2025",
    "Complete death fields only; 36 rows excluded; this is not age-specific pedestrian risk",
    "Reported crash deaths that were pedestrians (%)",
    percent=True,
)
