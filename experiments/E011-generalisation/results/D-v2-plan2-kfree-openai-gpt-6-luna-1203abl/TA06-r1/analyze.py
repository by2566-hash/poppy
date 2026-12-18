from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
FIRST_YEAR, LAST_YEAR = 2013, 2025
BOROUGH_FILTER = "UPPER(TRIM(borough)) IN ('BRONX', 'MANHATTAN')"
COMMON_WHERE = f"EXTRACT(YEAR FROM crash_date) BETWEEN {FIRST_YEAR} AND {LAST_YEAR} AND {BOROUGH_FILTER} AND number_of_motorist_injured IS NOT NULL AND number_of_motorist_killed IS NOT NULL"
FOOTNOTE = "Police-reported crashes only; no driver/trip/mile exposure. Motorist counts may include passengers."

con = duckdb.connect()
data_path_sql = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, borough, number_of_motorist_injured, number_of_motorist_killed FROM read_parquet('{data_path_sql}')")

pooled = con.execute(
    f"""
    SELECT
      CASE UPPER(TRIM(borough)) WHEN 'BRONX' THEN 'Bronx' ELSE 'Manhattan' END AS borough,
      COUNT(*) AS crash_rows,
      SUM(number_of_motorist_injured) AS motorist_injuries,
      SUM(number_of_motorist_killed) AS motorist_deaths,
      SUM(number_of_motorist_injured + number_of_motorist_killed) AS motorist_casualties,
      COUNT(*) FILTER (WHERE number_of_motorist_injured > 0 OR number_of_motorist_killed > 0) AS crashes_with_motorist_casualty
    FROM crashes
    WHERE {COMMON_WHERE}
    GROUP BY 1
    ORDER BY 1
    """
).df()
pooled["crashes_with_motorist_casualty_percent"] = pooled["crashes_with_motorist_casualty"] / pooled["crash_rows"] * 100
pooled["motorist_casualties_per_100_crashes"] = pooled["motorist_casualties"] / pooled["crash_rows"] * 100

annual = con.execute(
    f"""
    SELECT
      EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
      CASE UPPER(TRIM(borough)) WHEN 'BRONX' THEN 'Bronx' ELSE 'Manhattan' END AS borough,
      COUNT(*) AS crash_rows,
      COUNT(*) FILTER (WHERE number_of_motorist_injured > 0 OR number_of_motorist_killed > 0) AS crashes_with_motorist_casualty
    FROM crashes
    WHERE {COMMON_WHERE}
    GROUP BY 1, 2
    ORDER BY 1, 2
    """
).df()
annual["crashes_with_motorist_casualty_percent"] = annual["crashes_with_motorist_casualty"] / annual["crash_rows"] * 100

pooled.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")
pooled[["borough", "crash_rows", "crashes_with_motorist_casualty", "crashes_with_motorist_casualty_percent"]].to_csv(
    OUT / "values_2.csv", index=False, float_format="%.6f"
)
pooled[["borough", "crash_rows", "motorist_injuries", "motorist_deaths", "motorist_casualties", "motorist_casualties_per_100_crashes"]].to_csv(
    OUT / "values_3.csv", index=False, float_format="%.6f"
)
annual.to_csv(OUT / "values_4.csv", index=False, float_format="%.6f")

plt.rcParams.update({"font.size": 10, "axes.titlesize": 14, "axes.labelsize": 11})

def make_bar(value_column, ylabel, title, path, formatter):
    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    bars = ax.bar(pooled["borough"], pooled[value_column], color=["#276FBF", "#F28E2B"], width=0.58)
    ax.set_ylabel(ylabel)
    ax.set_title(title, pad=18)
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)
    for bar, value in zip(bars, pooled[value_column]):
        ax.annotate(formatter(value), (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    xytext=(0, 5), textcoords="offset points", ha="center", va="bottom", fontsize=10)
    fig.text(0.5, 0.015, FOOTNOTE, ha="center", fontsize=8, color="#444444")
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / path, dpi=180, bbox_inches="tight")
    plt.close(fig)


make_bar(
    "motorist_casualties", "Motorist casualties (count)",
    "Total motorist casualties in Bronx vs Manhattan crashes, 2013–2025",
    "option_1.png", lambda x: f"{x:,.0f}"
)
make_bar(
    "crashes_with_motorist_casualty_percent", "Crashes with ≥1 motorist casualty (%)",
    "Share of Bronx and Manhattan crashes with a motorist injury or death, 2013–2025",
    "option_2.png", lambda x: f"{x:.2f}%"
)
make_bar(
    "motorist_casualties_per_100_crashes", "Motorist casualties per 100 crashes",
    "Motorist casualties per 100 Bronx and Manhattan crashes, 2013–2025",
    "option_3.png", lambda x: f"{x:.2f}"
)

fig, ax = plt.subplots(figsize=(9.0, 5.2))
for borough, color in [("Bronx", "#276FBF"), ("Manhattan", "#F28E2B")]:
    series = annual[annual["borough"] == borough]
    ax.plot(series["year"], series["crashes_with_motorist_casualty_percent"], marker="o", linewidth=2,
            markersize=4, label=borough, color=color)
ax.set_title("Annual share of Bronx and Manhattan crashes with a motorist injury or death, 2013–2025", pad=18)
ax.set_xlabel("Year")
ax.set_ylabel("Crashes with ≥1 motorist casualty (%)")
ax.set_xticks(list(range(FIRST_YEAR, LAST_YEAR + 1, 1)))
ax.tick_params(axis="x", rotation=45)
ax.grid(alpha=0.25)
ax.legend(frameon=False)
fig.text(0.5, 0.015, FOOTNOTE, ha="center", fontsize=8, color="#444444")
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_4.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print("Pooled results:")
print(pooled.to_string(index=False))
print("\nAnnual crash-casualty shares:")
print(annual[["year", "borough", "crash_rows", "crashes_with_motorist_casualty", "crashes_with_motorist_casualty_percent"]].to_string(index=False))
