import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


DATA = Path("data/crashes.parquet")
OUT = Path("out")


def main():
    con = duckdb.connect()
    rows = con.execute(
        f"""
        SELECT year(crash_date) AS year,
               count(*) FILTER (WHERE number_of_persons_killed >= 1) AS fatal_crashes,
               count(*) FILTER (WHERE number_of_persons_killed IS NULL) AS missing_killed_count
        FROM read_parquet('{DATA}')
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
        GROUP BY year
        ORDER BY year
        """
    ).fetchall()
    con.close()

    expected_years = list(range(2013, 2026))
    by_year = {int(year): (int(count), int(missing)) for year, count, missing in rows}
    values = [(year, *by_year.get(year, (0, 0))) for year in expected_years]

    for option_id in (1, 2):
        with (OUT / f"values_{option_id}.csv").open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["year", "crashes_with_at_least_one_person_killed", "crashes_missing_persons_killed"])
            writer.writerows(values)

        years = [row[0] for row in values]
        counts = [row[1] for row in values]
        fig, ax = plt.subplots(figsize=(11, 6.2))
        if option_id == 1:
            ax.bar(years, counts, color="#3569a8", width=0.72)
            ax.set_xticks(years)
            ax.tick_params(axis="x", rotation=45)
        else:
            ax.plot(years, counts, color="#3569a8", marker="o", linewidth=2.4, markersize=6)
            ax.set_xticks(years)
            ax.tick_params(axis="x", rotation=45)
        ax.set_ylim(bottom=0)
        ax.set_title("Annual count of NYC police-reported crashes involving at least one person killed\n2013–2025", pad=18)
        ax.text(
            0.5, 1.01,
            "Excludes 36 crashes with missing killed-person counts; full Jan–Dec date coverage in every year.",
            transform=ax.transAxes, ha="center", va="bottom", fontsize=9, color="#444444",
        )
        ax.set_xlabel("Crash year")
        ax.set_ylabel("Crashes (each crash counted once)")
        ax.grid(axis="y", alpha=0.24)
        ax.set_axisbelow(True)
        fig.tight_layout(rect=(0, 0, 1, 0.94))
        fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
        plt.close(fig)


if __name__ == "__main__":
    main()
