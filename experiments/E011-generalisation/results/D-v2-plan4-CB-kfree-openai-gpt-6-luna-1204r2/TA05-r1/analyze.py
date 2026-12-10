import json
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
DATA = str(ROOT / "data" / "crashes.parquet")
YEARS = list(range(2013, 2026))
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
GROUP_CODES = {
    "SUV / station-wagon proxy": [
        "STATION WAGON/SPORT UTILITY VEHICLE",
        "SPORT UTILITY / STATION WAGON",
    ],
    "Sedan / passenger-car proxy": [
        "SEDAN",
        "2 DR SEDAN",
        "4 DR SEDAN",
        "PASSENGER VEHICLE",
    ],
}


def member_sql(codes):
    tests = [
        f"upper(trim(coalesce(cast({col} as varchar), ''))) IN ({', '.join(repr(code) for code in codes)})"
        for col in VEHICLE_COLUMNS
    ]
    return "(" + " OR ".join(tests) + ")"


con = duckdb.connect()
data = []
for group, codes in GROUP_CODES.items():
    member = member_sql(codes)
    rows = con.execute(
        f"SELECT year(crash_date) AS year, "
        f"count(*) AS eligible_crashes, "
        f"sum(CASE WHEN number_of_persons_injured > 0 OR number_of_persons_killed > 0 THEN 1 ELSE 0 END) "
        f"AS injury_or_death_crashes, "
        f"sum(number_of_persons_injured + number_of_persons_killed) AS persons_harmed "
        f"FROM read_parquet('{DATA}') "
        f"WHERE year(crash_date) BETWEEN 2013 AND 2025 AND {member} "
        f"AND number_of_persons_injured IS NOT NULL "
        f"AND number_of_persons_killed IS NOT NULL "
        f"GROUP BY year ORDER BY year"
    ).fetchall()
    for year, denominator, event_crashes, harmed in rows:
        data.append(
            {
                "year": year,
                "group": group,
                "eligible_crash_rows": denominator,
                "injury_or_death_crash_rows": event_crashes,
                "persons_injured_or_killed": harmed,
                "injury_or_death_crash_share": event_crashes / denominator,
                "mean_persons_injured_or_killed_per_crash": harmed / denominator,
            }
        )
con.close()

values = pd.DataFrame(data).sort_values(["year", "group"])
values.to_csv(OUT / "values_1.csv", index=False)
values.to_csv(OUT / "values_2.csv", index=False)

chart_specs = [
    (
        1,
        "injury_or_death_crash_share",
        "Annual share of proxy-involving crashes with injury or death",
        "Percent of crashes with at least one person injured or killed",
        lambda x: x * 100,
        "%",
        "SUV proxy includes station wagons; whole-crash outcomes are not vehicle-attributed, and groups overlap.",
    ),
    (
        2,
        "mean_persons_injured_or_killed_per_crash",
        "Annual mean people injured or killed per proxy-involving crash",
        "Mean persons injured + killed per crash row",
        lambda x: x,
        " people",
        "SUV proxy includes station wagons; whole-crash outcomes are not vehicle-attributed, and groups overlap.",
    ),
]

colors = {
    "SUV / station-wagon proxy": "#b23a48",
    "Sedan / passenger-car proxy": "#276678",
}
for option_id, metric, title, ylabel, transform, unit, limitation in chart_specs:
    fig, ax = plt.subplots(figsize=(10.5, 6.2))
    for group in GROUP_CODES:
        series = values.loc[values["group"] == group].sort_values("year")
        ax.plot(
            series["year"],
            transform(series[metric]),
            marker="o",
            linewidth=2.4,
            markersize=5,
            color=colors[group],
            label=group,
        )
    ax.set_title(f"{title} | NYC, 2013–2025", loc="left", fontsize=15, pad=20)
    ax.text(
        0,
        1.015,
        limitation,
        transform=ax.transAxes,
        fontsize=9,
        color="#4b5563",
        va="bottom",
    )
    ax.set_xlabel("Crash year")
    ax.set_ylabel(ylabel)
    ax.set_xticks(YEARS)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", color="#d9dee5", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="best")
    fig.tight_layout()
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

con.close()
