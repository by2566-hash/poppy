from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


DATA = "data/crashes.parquet"
OUT = Path("out")
YEARS = (2013, 2025)
OPTIONS = {
    1: {
        "column": "number_of_persons_killed",
        "value_name": "reported_persons_killed",
        "title": "People killed in NYC motor-vehicle crashes, Jan–Jun",
        "subtitle": "Complete first halves, 2013–2025 · Police-reported crashes; NULL death fields omitted",
        "ylabel": "Reported people killed",
    },
    2: {
        "column": "number_of_pedestrians_killed",
        "value_name": "reported_pedestrians_killed",
        "title": "Pedestrians killed in NYC motor-vehicle crashes, Jan–Jun",
        "subtitle": "Complete first halves, 2013–2025 · Pedestrian deaths only; police-reported crashes",
        "ylabel": "Reported pedestrians killed",
    },
}

con = duckdb.connect()
for option_id, option in OPTIONS.items():
    column = option["column"]
    data = con.execute(
        f"""
        SELECT
            year(crash_date)::INTEGER AS year,
            sum({column})::BIGINT AS {option['value_name']},
            count(*)::BIGINT AS crash_rows,
            count(*) FILTER (WHERE {column} IS NULL)::BIGINT AS rows_missing_death_count
        FROM read_parquet(?)
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date <= DATE '2025-06-30'
          AND month(crash_date) BETWEEN 1 AND 6
        GROUP BY year
        ORDER BY year
        """,
        [DATA],
    ).df()
    if data["year"].tolist() != list(range(YEARS[0], YEARS[1] + 1)):
        raise ValueError(f"Option {option_id}: unexpected year coverage")
    data.to_csv(OUT / f"values_{option_id}.csv", index=False)

    fig, ax = plt.subplots(figsize=(11, 6.2))
    bars = ax.bar(data["year"].astype(str), data[option["value_name"]], color="#176B87", width=0.76)
    ax.set_title(option["title"], loc="left", fontsize=17, fontweight="bold", pad=34)
    ax.text(0, 1.035, option["subtitle"], transform=ax.transAxes, fontsize=9.5, color="#555555")
    ax.set_ylabel(option["ylabel"])
    ax.set_xlabel("Crash year")
    ax.grid(axis="y", color="#D9E0E4", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(axis="x", rotation=45)
    maximum = data[option["value_name"]].idxmax()
    bars[maximum].set_color("#D35436")
    ax.annotate(
        f"{int(data.loc[maximum, option['value_name']]):,}",
        (maximum, data.loc[maximum, option["value_name"]]),
        xytext=(0, 6),
        textcoords="offset points",
        ha="center",
        fontsize=10,
        fontweight="bold",
    )
    fig.tight_layout()
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

con.close()
