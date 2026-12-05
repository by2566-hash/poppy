import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
DATA = (ROOT / "data" / "crashes.parquet").as_posix().replace("'", "''")
con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{DATA}')")

framings = [
    {
        "id": 1,
        "title": "Police-reported crashes per month — Manhattan borough records",
        "subtitle": "One row per crash; all reported crashes",
        "where": "",
        "ylabel": "Reported crash records",
        "filename": "option_1.png",
        "values_filename": "values_1.csv",
    },
    {
        "id": 2,
        "title": "Injury-involved reported crashes per month — Manhattan borough records",
        "subtitle": "Injury-involved means number_of_persons_injured > 0",
        "where": "AND number_of_persons_injured > 0",
        "ylabel": "Crash records with an injury",
        "filename": "option_2.png",
        "values_filename": "values_2.csv",
    },
]

for framing in framings:
    monthly = con.execute(
        f"""SELECT year(crash_date) AS year, month(crash_date) AS month, count(*) AS crash_count
            FROM crashes
            WHERE crash_date >= DATE '2024-01-01' AND crash_date < DATE '2026-01-01'
              AND upper(trim(borough)) = 'MANHATTAN' {framing['where']}
            GROUP BY 1, 2 ORDER BY 1, 2"""
    ).fetchall()
    counts = {(year, month): count for year, month, count in monthly}
    values = [
        {"year": year, "month": month, "crash_count": counts.get((year, month), 0)}
        for year in (2024, 2025)
        for month in range(1, 13)
    ]

    with (OUT / framing["values_filename"]).open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["year", "month", "crash_count"])
        writer.writeheader()
        writer.writerows(values)

    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    months = list(range(1, 13))
    for year, color, marker in ((2024, "#537895", "o"), (2025, "#c45b3c", "s")):
        ax.plot(
            months,
            [counts.get((year, month), 0) for month in months],
            label=str(year),
            color=color,
            marker=marker,
            linewidth=2.2,
            markersize=5.5,
        )
    ax.axvline(1, color="#555555", linestyle="--", linewidth=1.2, alpha=0.8)
    ax.annotate("Pricing begins (Jan 2025)", xy=(1, 0.98), xycoords=("data", "axes fraction"),
                xytext=(8, -5), textcoords="offset points", ha="left", va="top", fontsize=9)
    ax.set_xticks(months, ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
    ax.set_ylabel(framing["ylabel"])
    ax.set_xlabel("Calendar month (same month shown for both years)")
    ax.set_title(framing["title"], loc="left", fontsize=14, weight="bold", pad=18)
    ax.text(0, 1.015, framing["subtitle"], transform=ax.transAxes, fontsize=10, color="#444444", va="bottom")
    ax.legend(title="Calendar year", frameon=False, ncol=2, loc="upper right")
    ax.grid(axis="y", color="#dddddd", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(
        0.01,
        0.015,
        "Limitation: borough-level Manhattan is not the toll zone, and no vehicle-exposure denominator is available; counts do not establish a causal pricing effect.",
        fontsize=8.5,
        color="#444444",
    )
    fig.tight_layout(rect=(0, 0.06, 1, 0.98))
    fig.savefig(OUT / framing["filename"], dpi=180, bbox_inches="tight")
    plt.close(fig)

con.close()
