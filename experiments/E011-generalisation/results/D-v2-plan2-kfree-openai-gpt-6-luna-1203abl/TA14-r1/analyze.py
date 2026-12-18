import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
SOURCE = ROOT / "data" / "crashes.parquet"
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]


def main():
    con = duckdb.connect()
    source_sql = str(SOURCE).replace("'", "''")
    truck_expr = " OR ".join(f"regexp_matches(coalesce({c}, ''), '(?i)truck')" for c in TYPE_COLUMNS)
    rows = con.execute(f"""
        SELECT year(crash_date) AS year,
               count(*) AS truck_crashes_with_known_killed,
               count(*) FILTER (WHERE number_of_persons_killed > 0) AS fatal_crashes,
               sum(number_of_persons_killed) AS reported_deaths
        FROM read_parquet('{source_sql}')
        WHERE crash_date IS NOT NULL
          AND year(crash_date) BETWEEN 2013 AND 2025
          AND ({truck_expr})
          AND number_of_persons_killed IS NOT NULL
        GROUP BY year ORDER BY year
    """).fetchall()
    data = pd.DataFrame(rows, columns=["year", "truck_crashes_with_known_killed", "fatal_crashes", "reported_deaths"])
    data["fatal_crash_share_pct"] = data["fatal_crashes"] / data["truck_crashes_with_known_killed"] * 100

    descriptions = {
        1: ("fatal_crashes", "Truck-identified fatal NYC crashes per year", "Count of crashes with ≥1 reported person killed"),
        2: ("reported_deaths", "Reported deaths in truck-identified NYC crashes per year", "Sum of people reported killed in these crashes"),
        3: ("fatal_crash_share_pct", "Fatal-crash share among truck-identified NYC crashes", "Fatal crashes as a share of truck-identified crash rows (%)"),
    }
    footnote = "2013–2025 complete years; 'truck' must appear in a vehicle-type code. No truck-trip/mile exposure; coding may miss trucks."

    for option, (metric_col, title, y_label) in descriptions.items():
        path = OUT / f"values_{option}.csv"
        if option == 1:
            out = data[["year", "fatal_crashes", "truck_crashes_with_known_killed"]].rename(columns={
                "fatal_crashes": "fatal_truck_identified_crashes",
                "truck_crashes_with_known_killed": "truck_identified_crashes_denominator_context",
            })
        elif option == 2:
            out = data[["year", "reported_deaths", "truck_crashes_with_known_killed"]].rename(columns={
                "reported_deaths": "reported_deaths_in_truck_identified_crashes",
                "truck_crashes_with_known_killed": "truck_identified_crashes_context",
            })
        else:
            out = data[["year", "fatal_crash_share_pct", "fatal_crashes", "truck_crashes_with_known_killed"]].rename(columns={
                "fatal_crash_share_pct": "fatal_crash_share_percent",
                "fatal_crashes": "fatal_truck_identified_crashes_numerator",
                "truck_crashes_with_known_killed": "truck_identified_crashes_denominator",
            })
        out.to_csv(path, index=False, float_format="%.6f")

        fig, ax = plt.subplots(figsize=(10.5, 5.6))
        ax.plot(data["year"], data[metric_col], marker="o", linewidth=2.2, markersize=5, color="#176B87")
        ax.set_title(title, fontsize=15, weight="bold", pad=19)
        ax.text(0.5, 1.015, "Police-reported NYC crashes; complete calendar years", transform=ax.transAxes,
                ha="center", va="bottom", fontsize=10, color="#555555")
        ax.set_xlabel("Crash year")
        ax.set_ylabel(y_label)
        ax.set_xticks(data["year"])
        ax.tick_params(axis="x", rotation=45)
        ax.grid(axis="y", alpha=0.28)
        ax.spines[["top", "right"]].set_visible(False)
        if option == 3:
            ax.set_ylim(bottom=0)
            ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:.1f}%"))
        fig.text(0.5, 0.015, footnote, ha="center", fontsize=8.5, color="#555555")
        fig.tight_layout(rect=(0.02, 0.06, 0.98, 0.96))
        fig.savefig(OUT / f"option_{option}.png", dpi=180, bbox_inches="tight")
        plt.close(fig)


if __name__ == "__main__":
    main()
