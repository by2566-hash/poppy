from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
VEHICLE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
CAR_LABELS = [
    "PASSENGER VEHICLE",
    "SEDAN",
    "2 DR SEDAN",
    "4 DR SEDAN",
    "SPORT UTILITY / STATION WAGON",
    "STATION WAGON/SPORT UTILITY VEHICLE",
]


def sql_membership(labels):
    literals = ", ".join("'" + label.replace("'", "''") + "'" for label in labels)
    return " OR ".join(
        f"upper(trim(coalesce({column}, ''))) IN ({literals})" for column in VEHICLE_COLS
    )


def prepare_values(conn, plan_id, metric_label, outcome_expression, outcome_columns):
    taxi = sql_membership(["TAXI"])
    car = sql_membership(CAR_LABELS)
    group = f"""CASE
        WHEN ({taxi}) AND ({car}) THEN 'Both taxi and passenger-car-type'
        WHEN ({taxi}) THEN 'Taxi only'
        ELSE 'Passenger-car-type only'
    END"""
    selected = ", ".join(outcome_columns)
    conn.execute(f"""
        CREATE OR REPLACE TEMP VIEW plan_rows_{plan_id} AS
        SELECT year(crash_date) AS year, {group} AS vehicle_group, {selected},
               ({outcome_expression}) AS outcome
        FROM read_parquet('{DATA.as_posix()}')
        WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
          AND (({taxi}) OR ({car}))
          AND {' AND '.join(f'{column} IS NOT NULL' for column in outcome_columns)}
    """)
    result = conn.execute(f"""
        SELECT year, vehicle_group, count(*) AS eligible_crash_rows,
               count(*) FILTER (WHERE outcome) AS outcome_crash_rows,
               count(*) FILTER (WHERE outcome)::DOUBLE / count(*) AS outcome_share
        FROM plan_rows_{plan_id}
        GROUP BY year, vehicle_group ORDER BY year,
          CASE vehicle_group WHEN 'Taxi only' THEN 1 WHEN 'Passenger-car-type only' THEN 2 ELSE 3 END
    """).df()
    result = result.rename(columns={"vehicle_group": "group"})
    result["metric"] = metric_label
    result["year"] = result["year"].astype(int)
    result.to_csv(OUT / f"values_{plan_id}.csv", index=False, float_format="%.10f")
    return result


def chart(values, plan_id, title, footnote):
    groups = ["Taxi only", "Passenger-car-type only", "Both taxi and passenger-car-type"]
    colors = {
        "Taxi only": "#0072B2",
        "Passenger-car-type only": "#D55E00",
        "Both taxi and passenger-car-type": "#666666",
    }
    fig, ax = plt.subplots(figsize=(11.5, 6.5))
    for group in groups:
        part = values[values["group"] == group]
        ax.plot(part["year"], part["outcome_share"] * 100, marker="o", markersize=3.5,
                linewidth=2.0, label=group, color=colors[group],
                linestyle="--" if group.startswith("Both") else "-")
    ax.set_title(title, loc="left", fontsize=14, weight="bold", pad=16)
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Share of eligible crash rows (%)")
    ax.set_xticks(range(2013, 2026))
    ax.grid(axis="y", color="#dddddd", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, ncol=1, loc="best")
    fig.text(0.08, 0.018, footnote, ha="left", va="bottom", fontsize=8.5, color="#444444", wrap=True)
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    fig.savefig(OUT / f"option_{plan_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    conn = duckdb.connect()
    metric_1 = "Share of crashes with at least one person injured or killed"
    values_1 = prepare_values(
        conn,
        1,
        metric_1,
        "number_of_persons_injured > 0 OR number_of_persons_killed > 0",
        ["number_of_persons_injured", "number_of_persons_killed"],
    )
    chart(
        values_1,
        1,
        "Share of NYC police-reported crashes with injury or death, by vehicle type (2013-2025)",
        "Police-reported NYC crash rows, 2013-2025. Crash involvement is not trip risk or vehicle attribution; private ownership is unknown, and vehicle-type labels changed around 2016-2017.",
    )

    metric_2 = "Share of crashes with at least one person killed"
    values_2 = prepare_values(
        conn,
        2,
        metric_2,
        "number_of_persons_killed > 0",
        ["number_of_persons_killed"],
    )
    chart(
        values_2,
        2,
        "Share of NYC police-reported crashes with a death, by vehicle type (2013-2025)",
        "Police-reported NYC crash rows, 2013-2025. Crash involvement is not trip risk or vehicle attribution; private ownership is unknown, and vehicle-type labels changed around 2016-2017.",
    )
    print("Saved values and charts for plans 1 and 2.")


if __name__ == "__main__":
    main()
