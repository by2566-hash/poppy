from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
DATA = str(ROOT / "data" / "crashes.parquet").replace("'", "''")

con = duckdb.connect()
con.execute(f"""
    CREATE VIEW crashes AS
    SELECT crash_date, cross_street_name,
           number_of_persons_injured, number_of_persons_killed
    FROM read_parquet('{DATA}')
""")

loc = """CASE
    WHEN cross_street_name IS NULL OR TRIM(CAST(cross_street_name AS VARCHAR)) = '' THEN 'No cross street recorded (midblock proxy)'
    WHEN UPPER(TRIM(CAST(cross_street_name AS VARCHAR))) IN ('UNKNOWN','UNKN','N/A','NA','NONE','NULL','NOT PROVIDED','NOT KNOWN','UNSPECIFIED','?') THEN 'Unknown location'
    WHEN UPPER(TRIM(CAST(cross_street_name AS VARCHAR))) IN ('0','00','000','NIL') THEN 'Unknown location'
    ELSE 'Intersection (named cross street)'
END"""

data = con.execute(f"""
    SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
           {loc} AS location_group,
           COUNT(*) AS crashes,
           SUM(CASE WHEN number_of_persons_injured > 0 OR number_of_persons_killed > 0 THEN 1 ELSE 0 END) AS injury_or_fatal_crashes,
           SUM(number_of_persons_injured) AS persons_injured,
           SUM(number_of_persons_killed) AS persons_killed
    FROM crashes
    WHERE crash_date >= DATE '2017-01-01' AND crash_date < DATE '2025-01-01'
      AND number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
      AND {loc} IN ('Intersection (named cross street)', 'No cross street recorded (midblock proxy)')
    GROUP BY 1, 2 ORDER BY 1, 2
""").df()

data["injury_or_fatal_crash_pct"] = 100 * data["injury_or_fatal_crashes"] / data["crashes"]
data["persons_injured_or_killed"] = data["persons_injured"] + data["persons_killed"]
data["people_injured_or_killed_per_crash"] = data["persons_injured_or_killed"] / data["crashes"]
data.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")
data.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

colors = {
    "Intersection (named cross street)": "#b33b35",
    "No cross street recorded (midblock proxy)": "#176b87",
}
labels = {
    "Intersection (named cross street)": "Intersection (named cross street)",
    "No cross street recorded (midblock proxy)": "No cross street recorded (midblock proxy)",
}

def make_chart(metric, column, ylabel, title, output, percent=False):
    fig, ax = plt.subplots(figsize=(10, 5.8))
    fig.subplots_adjust(top=0.75, bottom=0.17, left=0.11, right=0.97)
    for category in labels:
        subset = data[data["location_group"] == category].sort_values("year")
        ax.plot(subset["year"], subset[column], marker="o", linewidth=2.6,
                markersize=6.5, color=colors[category], label=labels[category])
        last = subset.iloc[-1]
        annotation = f"{last[column]:.1f}%" if percent else f"{last[column]:.3f}"
        ax.annotate(annotation, (last["year"], last[column]), xytext=(7, 0),
                    textcoords="offset points", color=colors[category],
                    fontsize=9, fontweight="bold", va="center")
    ax.set_title(title, loc="left", fontsize=16, fontweight="bold", pad=36)
    ax.text(0, 1.05,
            "NYC police-reported crashes · complete years 2017–2024",
            transform=ax.transAxes, fontsize=10, color="#454545", va="bottom")
    ax.set_ylabel(ylabel, fontsize=10)
    ax.set_xlabel("Crash year", fontsize=10)
    ax.set_xticks(sorted(data["year"].unique()))
    ax.grid(axis="y", color="#d8d8d8", linewidth=0.8)
    ax.grid(axis="x", visible=False)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    fig.text(0.11, 0.035,
             "Location is inferred from cross_street_name; blank means no cross street recorded, not confirmed midblock.\n"
             "Crash records are not exposure-adjusted; this is severity per reported crash, not risk per trip.",
             fontsize=8.5, color="#555555", va="bottom")
    fig.savefig(OUT / output, dpi=180, facecolor="white")
    plt.close(fig)

make_chart(
    "Share of crashes with injury or death",
    "injury_or_fatal_crash_pct",
    "Crashes with ≥1 person injured or killed (%)",
    "NYC crashes: injury-or-death crashes by location proxy",
    "option_1.png",
    percent=True,
)
make_chart(
    "Mean persons injured or killed per crash",
    "people_injured_or_killed_per_crash",
    "People injured or killed per reported crash",
    "NYC crashes: injured or killed people per crash",
    "option_2.png",
)

print(data.to_string(index=False))
