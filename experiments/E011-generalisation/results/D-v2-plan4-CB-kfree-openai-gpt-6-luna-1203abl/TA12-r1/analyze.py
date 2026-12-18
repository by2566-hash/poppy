from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


DATA = Path("data/crashes.parquet")
OUT = Path("out")
START = "2013-01-01"
END = "2026-01-01"


def annual_values(where_clause: str, numerator_expr: str, scale: float, metric_label: str) -> pd.DataFrame:
    con = duckdb.connect()
    query = f"""
        SELECT year(crash_date) AS year,
               {numerator_expr} AS numerator,
               count(*) AS denominator
        FROM read_parquet('{DATA}')
        WHERE crash_date >= DATE '{START}'
          AND crash_date < DATE '{END}'
          AND {where_clause}
        GROUP BY year(crash_date)
        ORDER BY year
    """
    result = con.execute(query).fetchdf()
    con.close()
    result["metric_value"] = result["numerator"] / result["denominator"] * scale
    result["metric"] = metric_label
    return result


def save_option(option_id: int, data: pd.DataFrame, title: str, y_label: str, limitation: str,
                percent: bool = False) -> None:
    csv_path = OUT / f"values_{option_id}.csv"
    data.to_csv(csv_path, index=False, float_format="%.6f")

    fig, ax = plt.subplots(figsize=(10, 5.8))
    ax.plot(data["year"], data["metric_value"], color="#176B87", marker="o", linewidth=2.2)
    ax.set_title(title, fontsize=14, weight="bold", pad=25)
    ax.text(0.5, 1.015, limitation, transform=ax.transAxes, ha="center", va="bottom",
            fontsize=9, color="#444444", wrap=True)
    ax.set_xlabel("Crash year")
    ax.set_ylabel(y_label)
    ax.set_xticks(data["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    if percent:
        ax.set_ylim(bottom=0)
    fig.tight_layout()
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


OUT.mkdir(exist_ok=True)

option_1 = annual_values(
    "number_of_persons_injured IS NOT NULL AND number_of_persons_killed IS NOT NULL",
    "sum(CASE WHEN number_of_persons_injured > 0 OR number_of_persons_killed > 0 THEN 1 ELSE 0 END)",
    100.0,
    "Crashes with at least one person injured or killed (%)",
)
save_option(
    1,
    option_1,
    "Share of NYC police-reported crashes with injury or death (2013–2025)",
    "Crashes with ≥1 person injured or killed (%)",
    "Complete calendar years; 42 rows missing an outcome input excluded; recorded outcomes only.",
    percent=True,
)

option_2 = annual_values(
    "number_of_persons_killed IS NOT NULL",
    "sum(CASE WHEN number_of_persons_killed > 0 THEN 1 ELSE 0 END)",
    100.0,
    "Crashes with at least one person killed (%)",
)
save_option(
    2,
    option_2,
    "Share of NYC police-reported crashes with a death (2013–2025)",
    "Crashes with ≥1 person killed (%)",
    "Complete calendar years; 36 rows missing a death count excluded; fatality only, not nonfatal injury severity.",
    percent=True,
)

option_3 = annual_values(
    "number_of_persons_injured IS NOT NULL AND number_of_persons_killed IS NOT NULL",
    "sum(number_of_persons_injured + number_of_persons_killed)",
    1000.0,
    "Reported persons injured or killed per 1,000 eligible crashes",
)
save_option(
    3,
    option_3,
    "Recorded injured and killed persons per 1,000 NYC police-reported crashes (2013–2025)",
    "Recorded persons injured or killed per 1,000 crashes",
    "Complete calendar years; 42 rows missing an outcome input excluded; recorded casualties only.",
)
