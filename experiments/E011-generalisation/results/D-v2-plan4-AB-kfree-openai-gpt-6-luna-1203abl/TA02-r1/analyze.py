"""Create planned weekend/weekday crash severity summaries and charts."""
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
YEAR_FILTER = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"


def summarize(option_id: int, outcome_filter: str, outcome_description: str,
              title_metric: str, limitation: str) -> None:
    con = duckdb.connect()
    query = f"""
        SELECT
            CASE WHEN dayofweek(crash_date) IN (0, 6) THEN 'Weekend' ELSE 'Weekday' END AS day_type,
            COUNT(*) AS eligible_crashes,
            COUNT(*) FILTER (WHERE {outcome_filter}) AS outcome_crashes
        FROM read_parquet('{PARQUET}')
        WHERE {YEAR_FILTER}
          AND {outcome_description}
        GROUP BY day_type
        ORDER BY CASE day_type WHEN 'Weekday' THEN 1 ELSE 2 END
    """
    data = con.execute(query).df()
    con.close()
    data["percent"] = 100 * data["outcome_crashes"] / data["eligible_crashes"]
    data["metric"] = title_metric
    data.to_csv(OUT / f"values_{option_id}.csv", index=False)

    fig, ax = plt.subplots(figsize=(7.4, 5.2))
    bars = ax.bar(data["day_type"], data["percent"], color=["#4C78A8", "#F58518"])
    ax.set_ylabel("Eligible reported crashes with outcome (%)")
    ax.set_ylim(0, max(data["percent"]) * 1.22)
    ax.set_title(f"{title_metric}\nNYC police-reported crashes, 2013–2025", fontsize=13, pad=14)
    ax.text(0.5, 1.01, limitation, transform=ax.transAxes,
            ha="center", va="bottom", fontsize=8.4, wrap=True)
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)
    for bar, pct, numerator, denominator in zip(
        bars, data["percent"], data["outcome_crashes"], data["eligible_crashes"]
    ):
        ax.annotate(f"{pct:.2f}%\n({numerator:,} / {denominator:,})",
                    (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    xytext=(0, 5), textcoords="offset points", ha="center", va="bottom", fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    summarize(
        1,
        "number_of_persons_injured > 0 OR number_of_persons_killed > 0",
        "number_of_persons_injured IS NOT NULL AND number_of_persons_killed IS NOT NULL",
        "Crashes with at least one person injured or killed (% of crashes)",
        "Any injury is not clinically graded; no traffic-exposure denominator; incomplete outcomes excluded.",
    )
    summarize(
        2,
        "number_of_persons_killed > 0",
        "number_of_persons_killed IS NOT NULL",
        "Fatal crashes (% of crashes)",
        "Fatality is a narrow severity proxy; no traffic-exposure denominator; missing death counts excluded.",
    )
