from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


DATA = Path("data/crashes.parquet")
OUT = Path("out")
OUT.mkdir(exist_ok=True)

con = duckdb.connect()
data_path = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{data_path}')")

group_expr = """CASE
  WHEN regexp_matches(lower(trim(coalesce(vehicle_type_code1, ''))), 'suv|sport[ -]?utility') THEN 'SUV'
  WHEN regexp_matches(lower(trim(coalesce(vehicle_type_code1, ''))), 'sedan|passenger[ -]?vehicle') THEN 'Regular car'
  ELSE NULL
END"""

annual = con.execute(
    f"""SELECT year(crash_date) AS year, ({group_expr}) AS vehicle_group,
             count(*) AS eligible_crash_records,
             count(*) FILTER (WHERE number_of_persons_injured > 0 OR number_of_persons_killed > 0)
                 AS injury_or_death_crash_records,
             sum(number_of_persons_injured + number_of_persons_killed) AS reported_casualties
      FROM crashes
      WHERE year(crash_date) BETWEEN 2013 AND 2025
        AND ({group_expr}) IS NOT NULL
        AND number_of_persons_injured IS NOT NULL
        AND number_of_persons_killed IS NOT NULL
      GROUP BY year, vehicle_group
      ORDER BY year, vehicle_group"""
).df()

groups = ["SUV", "Regular car"]
years = list(range(2013, 2026))
full_index = pd.MultiIndex.from_product([years, groups], names=["year", "vehicle_group"])
annual = annual.set_index(["year", "vehicle_group"]).reindex(full_index, fill_value=0).reset_index()
annual["injury_or_death_share_percent"] = (
    100 * annual["injury_or_death_crash_records"] / annual["eligible_crash_records"]
)
annual["casualties_per_100_crashes"] = (
    100 * annual["reported_casualties"] / annual["eligible_crash_records"]
)

option1 = annual[[
    "year", "vehicle_group", "eligible_crash_records", "injury_or_death_crash_records",
    "injury_or_death_share_percent",
]].copy()
option1.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")

option2 = annual[[
    "year", "vehicle_group", "eligible_crash_records", "reported_casualties",
    "casualties_per_100_crashes",
]].copy()
option2.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")


def draw_chart(filename, title, value_column, ylabel, y_format, subtitle, ylim):
    fig, ax = plt.subplots(figsize=(11, 6.4))
    colors = {"SUV": "#c4493d", "Regular car": "#376996"}
    for vehicle_group in groups:
        d = annual[annual["vehicle_group"] == vehicle_group]
        ax.plot(
            d["year"], d[value_column], marker="o", linewidth=2.2, markersize=4.5,
            color=colors[vehicle_group], label=vehicle_group,
        )
    ax.set_title(title, loc="left", fontsize=15, weight="bold", pad=30)
    ax.text(0, 1.025, subtitle, transform=ax.transAxes, fontsize=9.3, color="#444444", va="bottom")
    ax.set_xlabel("Crash year (complete calendar years 2013–2025)")
    ax.set_ylabel(ylabel)
    ax.set_ylim(*ylim)
    ax.set_xticks(years)
    ax.tick_params(axis="x", rotation=45)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(y_format))
    ax.grid(axis="y", alpha=0.25)
    ax.legend(title="First coded vehicle type", frameon=False, ncol=2, loc="best")
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(
        0.01, 0.01,
        "Crash-record severity is not a vehicle-specific risk rate; injuries/deaths cannot be attributed to vehicle 1.",
        fontsize=8, color="#555555",
    )
    fig.tight_layout(rect=(0, 0.045, 1, 0.98))
    fig.savefig(OUT / filename, dpi=180, bbox_inches="tight")
    plt.close(fig)


draw_chart(
    "option_1.png",
    "Share of NYC crash records with injury or death\nSUV vs sedan/passenger-car first codes, 2013–2025",
    "injury_or_death_share_percent",
    "Crash records with ≥1 person injured or killed (%)",
    lambda x, _: f"{x:.0f}%",
    "Denominator: eligible crash records with both injury and death counts present; vehicle group from vehicle_type_code1.",
    (0, 50),
)

draw_chart(
    "option_2.png",
    "Reported casualties per 100 NYC crash records\nSUV vs sedan/passenger-car first codes, 2013–2025",
    "casualties_per_100_crashes",
    "Reported persons injured + killed per 100 crash records",
    lambda x, _: f"{x:.1f}",
    "Denominator: eligible crash records with both injury and death counts present; vehicle group from vehicle_type_code1.",
    (0, 60),
)

print(f"Saved annual data and charts for {annual['year'].nunique()} years × {annual['vehicle_group'].nunique()} groups")
