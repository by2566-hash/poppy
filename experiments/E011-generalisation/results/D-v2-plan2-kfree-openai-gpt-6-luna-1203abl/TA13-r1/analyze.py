import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
ZIP_GROUP = "CASE WHEN coalesce(regexp_full_match(trim(CAST(zip_code AS VARCHAR)), '[0-9]{5}') AND trim(CAST(zip_code AS VARCHAR)) NOT IN ('00000', '99999'), FALSE) THEN trim(CAST(zip_code AS VARCHAR)) ELSE 'ZIP missing/invalid' END"
OUTCOMES = "number_of_persons_injured, number_of_persons_killed"


def save_plot_values(option_id, frame, metric):
    valid = frame[frame["group"] != "ZIP missing/invalid"].copy()
    valid = valid.sort_values([metric, "group"], ascending=[False, True]).head(10)
    unknown = frame[frame["group"] == "ZIP missing/invalid"].copy()
    plot_data = pd.concat([valid, unknown], ignore_index=True)
    return plot_data


def draw(option_id, plot_data, metric, title, subtitle, x_label, fmt):
    plot_data = plot_data.sort_values(metric, ascending=True)
    colors = ["#9b9b9b" if value == "ZIP missing/invalid" else "#2563a6" for value in plot_data["group"]]
    fig_height = max(5.5, 0.42 * len(plot_data) + 2.2)
    fig, ax = plt.subplots(figsize=(11, fig_height))
    bars = ax.barh(plot_data["group"], plot_data[metric], color=colors)
    ax.set_xlabel(x_label)
    ax.set_ylabel("Recorded ZIP grouping")
    ax.set_title(title, loc="left", fontsize=14, fontweight="bold", pad=18)
    ax.text(0, 1.01, subtitle, transform=ax.transAxes, fontsize=9, va="bottom", color="#444444")
    ax.grid(axis="x", color="#dddddd", linewidth=0.7)
    ax.set_axisbelow(True)
    right = max(float(plot_data[metric].max()), 1) * 1.18
    ax.set_xlim(0, right)
    for bar, value in zip(bars, plot_data[metric]):
        label = fmt(value)
        ax.text(bar.get_width() + right * 0.012, bar.get_y() + bar.get_height() / 2, label, va="center", fontsize=8)
    fig.text(0.01, 0.015, "Blue bars: ten highest valid five-digit ZIP groups. Gray bar: records without a usable ZIP (30.48% of all records), shown separately.", fontsize=8, color="#555555")
    fig.tight_layout(rect=[0, 0.045, 1, 0.96])
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    parquet_path = str(DATA).replace("'", "''")
    con = duckdb.connect()
    for option_id in (1, 2):
        if option_id == 1:
            query = f"""
                SELECT {ZIP_GROUP} AS "group", count(*)::BIGINT AS crash_count
                FROM read_parquet('{parquet_path}')
                GROUP BY 1
            """
            frame = con.execute(query).df()
            metric = "crash_count"
            title = "Police-reported crash count by ZIP grouping | all NYC records, 2012–2026"
            subtitle = "Absolute crash totals; 2012 and 2026 are partial calendar years."
            x_label = "Number of police-reported crashes"
            fmt = lambda value: f"{int(value):,}"
            plot_data = save_plot_values(option_id, frame, metric)
            plot_data["metric"] = "police-reported crash count"
        else:
            query = f"""
                SELECT {ZIP_GROUP} AS "group",
                       count(*)::BIGINT AS crash_count,
                       sum(number_of_persons_injured)::BIGINT AS persons_injured,
                       sum(number_of_persons_killed)::BIGINT AS persons_killed,
                       sum(number_of_persons_injured + number_of_persons_killed)::BIGINT AS persons_harmed
                FROM read_parquet('{parquet_path}')
                WHERE number_of_persons_injured IS NOT NULL
                  AND number_of_persons_killed IS NOT NULL
                GROUP BY 1
            """
            frame = con.execute(query).df()
            metric = "persons_harmed"
            plot_data = save_plot_values(option_id, frame, metric)
            title = "Reported people injured or killed by ZIP grouping | complete-outcome NYC crashes"
            subtitle = "Complete-case totals; 8,919 missing-outcome crashes excluded (24.37% of 2026 rows); 2012 and 2026 are partial years."
            x_label = "Reported people injured or killed"
            fmt = lambda value: f"{int(value):,}"
            plot_data["metric"] = "reported persons injured plus killed"
        plot_data.to_csv(OUT / f"values_{option_id}.csv", index=False)
        draw(option_id, plot_data, metric, title, subtitle, x_label, fmt)
    con.close()


if __name__ == "__main__":
    main()
