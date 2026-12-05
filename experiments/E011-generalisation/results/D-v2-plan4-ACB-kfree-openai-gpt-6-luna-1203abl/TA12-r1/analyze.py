import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = str(ROOT / "data" / "crashes.parquet")
START_YEAR, END_YEAR = 2013, 2025

con = duckdb.connect()
base = f"""
    FROM read_parquet('{PARQUET}')
    WHERE year(crash_date) BETWEEN {START_YEAR} AND {END_YEAR}
      AND number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
"""

rows = con.execute(
    f"""
    SELECT
      year(crash_date) AS year,
      count(*) AS eligible_crash_rows,
      sum(number_of_persons_injured + number_of_persons_killed) AS total_casualties,
      count(*) FILTER (
        WHERE number_of_persons_injured + number_of_persons_killed > 0
      ) AS crashes_with_casualties,
      count(*) FILTER (WHERE number_of_persons_killed > 0) AS fatal_crashes
    {base}
    GROUP BY 1 ORDER BY 1
    """
).fetchall()

framings = {
    1: {
        "series": "mean_casualties_per_crash",
        "y_label": "Reported injured + killed people per crash",
        "title": "Mean reported injured or killed people per NYC crash (2013–2025)",
        "subtitle": "Complete-report crashes only; partial years excluded; not an injury-severity scale",
        "numerator": "total_casualties",
        "calculate": lambda r: r[2] / r[1],
    },
    2: {
        "series": "share_crashes_with_casualties_percent",
        "y_label": "Crashes with ≥1 injured or killed person (%)",
        "title": "Share of NYC crashes with a reported casualty (2013–2025)",
        "subtitle": "Complete-report crashes only; partial years excluded; not severity among casualty crashes",
        "numerator": "crashes_with_casualties",
        "calculate": lambda r: 100 * r[3] / r[1],
    },
    3: {
        "series": "share_fatal_crashes_percent",
        "y_label": "Crashes with ≥1 person killed (%)",
        "title": "Share of NYC crashes with a reported death (2013–2025)",
        "subtitle": "Complete-report crashes only; partial years excluded; nonfatal injury severity is not shown",
        "numerator": "fatal_crashes",
        "calculate": lambda r: 100 * r[4] / r[1],
    },
}

for framing_id, spec in framings.items():
    data_rows = []
    for row in rows:
        year, eligible, casualties, with_casualties, fatal = row
        value = spec["calculate"](row)
        numerator = {
            "total_casualties": casualties,
            "crashes_with_casualties": with_casualties,
            "fatal_crashes": fatal,
        }[spec["numerator"]]
        data_rows.append(
            {
                "year": year,
                "eligible_crash_rows": eligible,
                "numerator": numerator,
                spec["series"]: value,
            }
        )

    values_path = OUT / f"values_{framing_id}.csv"
    with values_path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(data_rows[0]))
        writer.writeheader()
        writer.writerows(data_rows)

    years = [row["year"] for row in data_rows]
    values = [row[spec["series"]] for row in data_rows]
    fig, ax = plt.subplots(figsize=(10, 5.8))
    ax.plot(years, values, marker="o", linewidth=2.2, color="#176B87")
    ax.set_title(spec["title"], fontsize=14, weight="bold", pad=24)
    ax.text(
        0.5,
        1.015,
        spec["subtitle"],
        transform=ax.transAxes,
        ha="center",
        va="bottom",
        fontsize=9,
        color="#555555",
    )
    ax.set_xlabel("Crash year")
    ax.set_ylabel(spec["y_label"])
    ax.set_xticks(years)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.28)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / f"option_{framing_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    print(f"Framing {framing_id}: {data_rows}")
