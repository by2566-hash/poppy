from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
YEARS = (2013, 2025)
UNKNOWN_CROSS_STREET = (
    "", "UNKNOWN", "UNKN", "UNKNWN", "UNSPECIFIED", "N/A", "NA", "NAN",
    "NONE", "NULL", "MISSING", "NO DATA", "NO INFORMATION", "NO CROSS STREET",
    "NO CROSS STREET PROVIDED", "NOT AVAILABLE", "NOT PROVIDED", "NOT REPORTED",
    "NOT KNOWN", "NOT APPLICABLE", "-", "0",
)
GROUP_NAMES = ["Named cross street (intersection proxy)", "Cross street missing/unknown"]
COLORS = ["#176B87", "#D17A22"]

con = duckdb.connect()
data_literal = str(DATA).replace("'", "''")
con.execute("CREATE VIEW crashes AS SELECT crash_date, cross_street_name, "
            "number_of_persons_injured, number_of_persons_killed FROM read_parquet('" + data_literal + "')")
unknown_sql = ",".join("?" for _ in UNKNOWN_CROSS_STREET)
group_expr = f"""CASE WHEN cross_street_name IS NULL
    OR UPPER(TRIM(cross_street_name)) IN ({unknown_sql})
    THEN 'Cross street missing/unknown'
    ELSE 'Named cross street (intersection proxy)' END"""


def save_line_chart(frame, y_column, y_label, title, subtitle, path, y_format=None):
    fig, ax = plt.subplots(figsize=(10, 5.8))
    for group, color in zip(GROUP_NAMES, COLORS):
        rows = frame[frame["location_group"] == group].sort_values("year")
        ax.plot(rows["year"], rows[y_column], marker="o", markersize=4,
                linewidth=2.4, label=group, color=color)
    ax.set_title(title, loc="left", fontsize=15, fontweight="bold", pad=35)
    ax.text(0, 1.035, subtitle, transform=ax.transAxes, fontsize=9.5,
            color="#4A5560", va="bottom")
    ax.set_xlabel("Calendar year")
    ax.set_ylabel(y_label)
    ax.set_xticks(list(range(YEARS[0], YEARS[1] + 1, 2)) + ([YEARS[1]] if YEARS[1] % 2 else []))
    ax.grid(axis="y", color="#D8DEE3", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.16),
              ncol=2, fontsize=9)
    if y_format:
        ax.yaxis.set_major_formatter(y_format)
    fig.text(0.01, 0.01,
             "Source: NYC police-reported motor vehicle crashes. Partial years 2012 and 2026 excluded.",
             fontsize=8, color="#5D6870")
    fig.tight_layout(rect=(0, 0.2, 1, 0.94))
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


count_sql = f"""
    SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
           {group_expr} AS location_group,
           COUNT(*) AS crash_count
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year, location_group
    ORDER BY year, location_group
"""
count_rows = con.execute(count_sql, [*UNKNOWN_CROSS_STREET]).fetchdf()
annual_total = count_rows.groupby("year")["crash_count"].sum().rename("annual_crashes")
count_rows = count_rows.merge(annual_total, on="year")
count_rows.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")
save_line_chart(
    count_rows, "crash_count", "Police-reported crash records",
    "NYC police-reported crash counts by cross-street status, 2013–2025",
    "Cross-street status is only an intersection proxy; records without usable cross-street information are not confirmed mid-block.",
    OUT / "option_1.png",
)

casualty_sql = f"""
    SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
           {group_expr} AS location_group,
           COUNT(*) AS eligible_crashes,
           SUM(number_of_persons_injured) AS people_injured,
           SUM(number_of_persons_killed) AS people_killed
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
      AND number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
    GROUP BY year, location_group
    ORDER BY year, location_group
"""
casualties = con.execute(casualty_sql, [*UNKNOWN_CROSS_STREET]).fetchdf()
casualties["people_injured"] = casualties["people_injured"].astype("int64")
casualties["people_killed"] = casualties["people_killed"].astype("int64")
casualties["reported_casualties"] = casualties["people_injured"] + casualties["people_killed"]
casualties["casualties_per_crash"] = casualties["reported_casualties"] / casualties["eligible_crashes"]
casualties.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")
save_line_chart(
    casualties, "casualties_per_crash", "Reported injured-or-killed people per crash",
    "Reported injured-or-killed people per NYC police-reported crash, 2013–2025",
    "Casualties = reported injured + killed people; cross-street status does not confirm intersection versus mid-block location.",
    OUT / "option_2.png",
)
