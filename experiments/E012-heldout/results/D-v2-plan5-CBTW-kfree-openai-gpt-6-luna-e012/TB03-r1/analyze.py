from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data" / "crashes.parquet"
OUT = BASE / "out"
FIRST_YEAR, LAST_YEAR = 2013, 2025
PLACEHOLDERS = [
    "", "UNKNOWN", "UNK", "UNSPECIFIED", "NONE", "NULL", "NAN", "N/A",
    "NA", "NOT PROVIDED", "NOT AVAILABLE", "0", "-", "?",
]
PLACEHOLDER_SQL = ", ".join("'" + value.replace("'", "''") + "'" for value in PLACEHOLDERS)
data_path = str(DATA).replace("'", "''")
con = duckdb.connect()

base_sql = f"""
    SELECT year(crash_date)::INTEGER AS year,
           CASE WHEN cross_street_name IS NULL
                     OR trim(cross_street_name) = ''
                     OR upper(trim(cross_street_name)) IN ({PLACEHOLDER_SQL})
                THEN 'No cross street recorded'
                ELSE 'Cross street recorded' END AS location_recording_group,
           number_of_persons_injured,
           number_of_persons_killed
    FROM read_parquet('{data_path}')
    WHERE crash_date >= DATE '{FIRST_YEAR}-01-01'
      AND crash_date < DATE '{LAST_YEAR + 1}-01-01'
"""

# Framing 1: raw annual crash-row counts, with all rows retained.
counts = con.execute(f"""
    SELECT year, location_recording_group, count(*)::BIGINT AS crash_rows
    FROM ({base_sql})
    GROUP BY year, location_recording_group
    ORDER BY year, location_recording_group
""").df()
counts.to_csv(OUT / "values_1.csv", index=False)

# Framing 2: among records with both totals present, share with any reported harm.
injury_share = con.execute(f"""
    SELECT year, location_recording_group,
           count(*)::BIGINT AS denominator_crash_rows,
           count(*) FILTER (WHERE number_of_persons_injured > 0 OR number_of_persons_killed > 0)::BIGINT AS crashes_with_injury_or_death,
           count(*) FILTER (WHERE number_of_persons_injured > 0 OR number_of_persons_killed > 0)::DOUBLE / count(*) AS share_with_injury_or_death
    FROM ({base_sql})
    WHERE number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
    GROUP BY year, location_recording_group
    ORDER BY year, location_recording_group
""").df()
injury_share.to_csv(OUT / "values_2.csv", index=False)

# Framing 3: mean total reported persons injured plus killed per crash.
severity = con.execute(f"""
    SELECT year, location_recording_group,
           count(*)::BIGINT AS denominator_crash_rows,
           sum(number_of_persons_injured + number_of_persons_killed)::BIGINT AS people_injured_or_killed,
           avg(number_of_persons_injured + number_of_persons_killed)::DOUBLE AS mean_people_injured_or_killed_per_crash
    FROM ({base_sql})
    WHERE number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
    GROUP BY year, location_recording_group
    ORDER BY year, location_recording_group
""").df()
severity.to_csv(OUT / "values_3.csv", index=False)

COLORS = {
    "Cross street recorded": "#d1495b",
    "No cross street recorded": "#00798c",
}
ORDER = ["Cross street recorded", "No cross street recorded"]
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def line_chart(df, metric_col, title, ylabel, filename, as_percent=False, decimals=1, footnote=""):
    fig, ax = plt.subplots(figsize=(10.2, 6.1))
    for group in ORDER:
        series = df[df.location_recording_group == group].sort_values("year")
        y = series[metric_col] * (100 if as_percent else 1)
        ax.plot(series.year, y, marker="o", markersize=4.5, linewidth=2.5,
                color=COLORS[group], label=group)
    ax.set_title(title, loc="left", fontsize=17, pad=15)
    ax.text(0, 1.025, "By cross-street recording group · full calendar years",
            transform=ax.transAxes, fontsize=10.5, color="#4b5563")
    ax.set_xlabel("Crash year", labelpad=9)
    ax.set_ylabel(ylabel, labelpad=9)
    ax.set_xticks(list(range(FIRST_YEAR, LAST_YEAR + 1)))
    ax.tick_params(axis="x", rotation=35)
    ax.grid(axis="y", color="#d9dee5", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="best")
    if as_percent:
        ax.set_ylim(bottom=0)
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    else:
        ax.set_ylim(bottom=0)
    ax.text(0, -0.23, footnote, transform=ax.transAxes, ha="left", va="top",
            fontsize=8.4, color="#4b5563", wrap=True)
    fig.subplots_adjust(left=0.10, right=0.98, top=0.86, bottom=0.28)
    fig.savefig(OUT / filename, dpi=180, bbox_inches="tight")
    plt.close(fig)


line_chart(
    counts, "crash_rows",
    "NYC police-reported crash counts by cross-street status, 2013–2025",
    "Crash rows per year",
    "option_1.png",
    footnote="A recorded cross street is only an intersection proxy; no cross street recorded does not confirm a midblock crash. Counts show reported crash burden, not risk per trip; 2012 and partial 2026 excluded.",
)
line_chart(
    injury_share, "share_with_injury_or_death",
    "Share of NYC police-reported crashes involving injury or death, 2013–2025",
    "Share of crashes",
    "option_2.png",
    as_percent=True,
    footnote="Share of crashes with ≥1 person injured or killed among rows with both totals reported. A recorded cross street is only an intersection proxy; no cross street recorded does not confirm midblock. No exposure denominator; partial years excluded.",
)
line_chart(
    severity, "mean_people_injured_or_killed_per_crash",
    "Mean injured or killed people per NYC police-reported crash, 2013–2025",
    "Mean people injured + killed per crash",
    "option_3.png",
    footnote="Mean reported persons injured plus killed per crash, among rows with both totals reported. A recorded cross street is only an intersection proxy; no cross street recorded does not confirm midblock. No exposure denominator; partial years excluded.",
)

print("Saved three yearly analyses, plotted-value CSVs, and charts.")
