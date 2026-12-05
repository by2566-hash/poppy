import csv
import json
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"


def main(option_id):
    plan_doc = json.loads((OUT / f"plan_{option_id}.json").read_text())
    year_start, year_end = map(int, plan_doc["final_plan"]["years"].split(" ")[0].split("-"))
    con = duckdb.connect()
    con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{DATA}')")
    if option_id == 1:
        available = "number_of_persons_injured IS NOT NULL AND number_of_persons_killed IS NOT NULL"
        serious = "number_of_persons_injured > 0 OR number_of_persons_killed > 0"
        outcome_label = "at least one person injured or killed"
        metric_title = "Crashes with injury or death"
    else:
        available = "number_of_persons_killed IS NOT NULL"
        serious = "number_of_persons_killed > 0"
        outcome_label = "at least one person killed"
        metric_title = "Fatal crashes"

    rows = con.execute(f"""
        SELECT YEAR(crash_date) AS year,
               CASE WHEN DAYOFWEEK(crash_date) IN (0, 6) THEN 'Weekend' ELSE 'Weekday' END AS day_type,
               COUNT(*) FILTER (WHERE {serious}) AS serious_crashes,
               COUNT(*) AS eligible_crashes,
               100.0 * COUNT(*) FILTER (WHERE {serious}) / COUNT(*) AS serious_share_pct
        FROM crashes
        WHERE crash_date >= DATE '{year_start}-01-01' AND crash_date < DATE '{year_end + 1}-01-01'
          AND {available}
        GROUP BY year, day_type
        ORDER BY year, CASE WHEN day_type = 'Weekday' THEN 0 ELSE 1 END
    """).fetchall()
    con.close()

    csv_path = OUT / f"values_{option_id}.csv"
    with csv_path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["year", "day_type", "serious_crashes", "eligible_crashes", "serious_share_pct"])
        writer.writerows(rows)

    fig, ax = plt.subplots(figsize=(10, 5.8))
    colors = {"Weekday": "#3569a8", "Weekend": "#d97824"}
    for day_type in ("Weekday", "Weekend"):
        series = [r for r in rows if r[1] == day_type]
        ax.plot([r[0] for r in series], [r[4] for r in series], marker="o", linewidth=2, markersize=4,
                label=day_type, color=colors[day_type])
    ax.set_title(f"{metric_title} among police-reported NYC crashes, {year_start}–{year_end}", fontsize=14, pad=14)
    ax.text(0.5, 1.015, "Annual share of crashes with " + outcome_label +
            "; crash-row share, not exposure-adjusted risk; partial years omitted",
            transform=ax.transAxes, ha="center", va="bottom", fontsize=9, color="#444444")
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Crashes meeting outcome definition (% of eligible crashes)")
    tick_precision = 1 if option_id == 1 else 2
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, position: f"{value:.{tick_precision}f}%"))
    ax.set_xticks(range(2013, 2026, 2))
    ax.grid(axis="y", alpha=0.25)
    ax.legend(title="Crash day")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    for option in (1, 2):
        main(option)
