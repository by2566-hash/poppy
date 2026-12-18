from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
ANALYSES = [
    (1, "number_of_persons_killed", "Reported persons killed", "Annual reported persons killed in NYC motor-vehicle crashes, 2014–2025"),
    (2, "number_of_pedestrians_killed", "Reported pedestrians killed", "Annual reported pedestrians killed in NYC motor-vehicle crashes, 2014–2025"),
]


def main():
    data_path = str(DATA).replace("'", "''")
    con = duckdb.connect()
    for option_id, outcome, y_label, title in ANALYSES:
        query = f"""
            SELECT year(crash_date) AS year, sum({outcome}) AS deaths
            FROM read_parquet('{data_path}')
            WHERE crash_date >= DATE '2014-01-01'
              AND crash_date < DATE '2026-01-01'
              AND {outcome} IS NOT NULL
            GROUP BY year ORDER BY year
        """
        values = con.execute(query).df()
        values["deaths"] = values["deaths"].astype(int)
        values.to_csv(OUT / f"values_{option_id}.csv", index=False)

        fig, ax = plt.subplots(figsize=(10, 5.8))
        ax.plot(values["year"], values["deaths"], marker="o", linewidth=2.2, color="#176B87")
        ax.set_xticks(values["year"])
        ax.tick_params(axis="x", rotation=45)
        ax.set_ylabel(y_label)
        ax.set_xlabel("Crash year")
        ax.set_title(title, loc="left", fontsize=14, weight="bold", pad=25)
        fig.text(
            0.125,
            0.91,
            "Descriptive police-reported crash counts; not an estimate of lives saved by Vision Zero",
            ha="left",
            fontsize=9,
            color="#444444",
        )
        ax.grid(axis="y", alpha=0.25)
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout(rect=[0, 0, 1, 0.88])
        fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
        plt.close(fig)
    con.close()


if __name__ == "__main__":
    main()
