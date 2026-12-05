from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
PARQUET = ROOT / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
PRIVATE_CAR_CODES = [
    "PASSENGER VEHICLE",
    "SEDAN",
    "4 DR SEDAN",
    "2 DR SEDAN",
    "SPORT UTILITY / STATION WAGON",
    "STATION WAGON/SPORT UTILITY VEHICLE",
]


def presence(codes):
    return " OR ".join(
        f"upper(trim(coalesce(cast({col} AS VARCHAR), ''))) IN ({', '.join(repr(x) for x in codes)})"
        for col in VEHICLE_COLUMNS
    )


taxi = presence(["TAXI"])
private_car_proxy = presence(PRIVATE_CAR_CODES)


def analyze(outcome_col, file_id):
    parquet_sql_path = str(PARQUET).replace("'", "''")
    con = duckdb.connect()
    con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{parquet_sql_path}')")
    result = []
    for year in range(2013, 2026):
        for category, condition in [
            ("TAXI", taxi),
            ("PRIVATE-CAR-TYPE PROXY", private_car_proxy),
        ]:
            denominator, outcome_crashes = con.execute(
                f"""SELECT count(*) FILTER (WHERE {outcome_col} IS NOT NULL) AS denominator,
                           count(*) FILTER (WHERE {outcome_col} > 0) AS outcome_crashes
                    FROM crashes
                    WHERE year(crash_date) = ? AND ({condition})""",
                [year],
            ).fetchone()
            share = outcome_crashes / denominator if denominator else None
            result.append(
                {
                    "year": year,
                    "vehicle_category": category,
                    "crashes_in_denominator": denominator,
                    "crashes_with_outcome": outcome_crashes,
                    "outcome_share": share,
                    "outcome_percent": share * 100 if share is not None else None,
                }
            )
    df = pd.DataFrame(result)
    df.to_csv(OUT / f"values_{file_id}.csv", index=False)
    con.close()
    return df


def draw(df, metric, outcome_label, file_id):
    fig, ax = plt.subplots(figsize=(11, 6.4))
    palette = {"TAXI": "#1769aa", "PRIVATE-CAR-TYPE PROXY": "#ef7d00"}
    for category in ["TAXI", "PRIVATE-CAR-TYPE PROXY"]:
        series = df[df.vehicle_category == category]
        ax.plot(
            series.year,
            series.outcome_percent,
            marker="o",
            linewidth=2.2,
            markersize=5,
            color=palette[category],
            label="Taxi-coded" if category == "TAXI" else "Private-car-type proxy",
        )
    ax.set_xticks(range(2013, 2026))
    ax.set_ylabel(f"Crashes with {outcome_label} (%)")
    ax.set_xlabel("Crash year")
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False, loc="best")
    fig.suptitle(
        f"{metric}: taxi-coded vs private-car-type crashes, NYC (2013–2025)",
        fontsize=14,
        fontweight="bold",
        y=0.98,
    )
    fig.text(
        0.5,
        0.935,
        "Crash-level shares, not safety per trip; car-type code labels shift in 2016–17.",
        ha="center",
        fontsize=9.5,
        color="#444444",
    )
    fig.text(
        0.01,
        0.012,
        f"Outcome: {outcome_label}; category presence is identified in any of five vehicle-type fields.",
        ha="left",
        fontsize=8.5,
        color="#555555",
    )
    fig.tight_layout(rect=[0.02, 0.06, 0.98, 0.90])
    fig.savefig(OUT / f"option_{file_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


injury = analyze("number_of_persons_injured", 1)
draw(injury, "Injury-crash share", "at least one person injured", 1)

fatal = analyze("number_of_persons_killed", 2)
draw(fatal, "Fatal-crash share", "at least one person killed", 2)

print("Saved values_1.csv, values_2.csv, option_1.png, and option_2.png")
