import csv
import json
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "crashes.parquet"
FIRST_YEAR = 2013
LAST_YEAR = 2025
FACTOR_COLUMNS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]


def analyze(option_id):
    plan = json.loads((OUT / f"plan_{option_id}.json").read_text())["final_plan"]
    con = duckdb.connect()
    data_path = str(DATA).replace("'", "''")
    alcohol_match = " OR ".join(
        f"lower(trim(coalesce({col}, ''))) = 'alcohol involvement'" for col in FACTOR_COLUMNS
    )
    query = f"""
        SELECT year(crash_date) AS year,
               count(*) FILTER (WHERE {alcohol_match}) AS alcohol_recorded_crash_rows,
               count(*) AS all_crash_rows
        FROM read_parquet('{data_path}')
        WHERE crash_date IS NOT NULL
          AND year(crash_date) BETWEEN {FIRST_YEAR} AND {LAST_YEAR}
        GROUP BY 1
        ORDER BY 1
    """
    data = con.execute(query).fetchdf()
    data["alcohol_recorded_share_percent"] = (
        100 * data["alcohol_recorded_crash_rows"] / data["all_crash_rows"]
    )

    values_path = OUT / f"values_{option_id}.csv"
    if option_id == 1:
        columns = ["year", "alcohol_recorded_crash_rows", "all_crash_rows"]
    else:
        columns = ["year", "alcohol_recorded_crash_rows", "all_crash_rows", "alcohol_recorded_share_percent"]
    data[columns].to_csv(values_path, index=False, quoting=csv.QUOTE_MINIMAL)

    fig, ax = plt.subplots(figsize=(10, 5.8))
    if option_id == 1:
        ax.plot(data["year"], data["alcohol_recorded_crash_rows"], marker="o", linewidth=2.2, color="#20639B")
        ax.set_ylabel("Crash rows")
        ax.set_title("Annual count of NYC crashes with alcohol explicitly recorded\nas a contributing factor (2013–2025)", loc="left", fontsize=14, weight="bold", pad=18)
    else:
        ax.plot(data["year"], data["alcohol_recorded_share_percent"], marker="o", linewidth=2.2, color="#ED553B")
        ax.set_ylabel("Share of all crash rows (%)")
        ax.set_title("Annual share of NYC crash rows with alcohol explicitly recorded\nas a contributing factor (2013–2025)", loc="left", fontsize=14, weight="bold", pad=18)
    ax.text(
        0,
        1.01,
        "Police-reported contributing-factor codes only; unknown factors are not assumed alcohol-negative. Partial years excluded.",
        transform=ax.transAxes,
        fontsize=9,
        color="#555555",
        va="bottom",
    )
    ax.set_xlabel("Crash year")
    ax.set_xticks(data["year"].tolist())
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    analyze(1)
    analyze(2)
