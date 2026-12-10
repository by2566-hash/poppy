from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
YEARS = list(range(2013, 2026))
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
SUV_LABEL = "SUV / station-wagon-labeled vehicle involved"
CAR_LABEL = "Sedan / passenger-car-labeled vehicle involved"

con = duckdb.connect()
parquet = str(ROOT / "data" / "crashes.parquet").replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{parquet}')")
suv_any = " OR ".join(
    f"regexp_matches(upper(coalesce(cast({col} AS varchar), '')), 'STATION WAGON|SPORT UTILITY')"
    for col in TYPE_COLS
)
car_any = " OR ".join(
    f"regexp_matches(upper(coalesce(cast({col} AS varchar), '')), 'SEDAN|PASSENGER VEHICLE')"
    for col in TYPE_COLS
)

query = f"""
WITH selected AS (
    SELECT year(crash_date) AS year,
           ({suv_any}) AS suv_group,
           ({car_any}) AS car_group,
           number_of_persons_injured AS injured,
           number_of_persons_killed AS killed
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
      AND number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
), expanded AS (
    SELECT year, '{SUV_LABEL}' AS vehicle_group, injured, killed
    FROM selected WHERE suv_group
    UNION ALL
    SELECT year, '{CAR_LABEL}' AS vehicle_group, injured, killed
    FROM selected WHERE car_group
)
SELECT year, vehicle_group, count(*) AS denominator,
       sum(injured + killed) AS persons_injured_or_killed,
       sum(CASE WHEN injured > 0 OR killed > 0 THEN 1 ELSE 0 END) AS injury_or_death_crashes
FROM expanded
GROUP BY year, vehicle_group
ORDER BY year, vehicle_group
"""
raw = con.execute(query).fetchdf()
rows = []
for _, r in raw.iterrows():
    for metric_id, numerator in [
        (1, int(r["persons_injured_or_killed"])),
        (2, int(r["injury_or_death_crashes"])),
    ]:
        rows.append(
            {
                "option_id": metric_id,
                "year": int(r["year"]),
                "group": r["vehicle_group"],
                "numerator": numerator,
                "denominator": int(r["denominator"]),
                "metric_value": numerator / int(r["denominator"]),
                "plotted_value": (100 * numerator / int(r["denominator"])) if metric_id == 2 else (numerator / int(r["denominator"])),
            }
        )
values = pd.DataFrame(rows)

for option_id in (1, 2):
    plotted = values[values.option_id == option_id].copy()
    plotted.to_csv(OUT / f"values_{option_id}.csv", index=False)
    fig, ax = plt.subplots(figsize=(11, 6.4))
    for group, label, color in [
        (SUV_LABEL, SUV_LABEL, "#d55e00"),
        (CAR_LABEL, CAR_LABEL, "#0072b2"),
    ]:
        series = plotted[plotted.group == group].sort_values("year")
        y = series.plotted_value
        ax.plot(series.year, y, marker="o", linewidth=2.4, markersize=5, label=label, color=color)
    ax.set_xlabel("Crash year")
    if option_id == 1:
        ax.set_ylabel("People injured or killed per crash")
        title = "Mean people injured or killed per crash, by vehicle-type-involved crash"
    else:
        ax.set_ylabel("Crashes with ≥1 injured or killed person (%)")
        title = "Share of vehicle-type-involved crashes with ≥1 injured or killed person"
    ax.set_title(title + "\nNYC police-reported crashes, 2013–2025", fontsize=14, pad=15)
    fig.text(
        0.5,
        0.015,
        "Type labels combine SUVs with station wagons; crash groups overlap. Vehicle-type labels change in 2016.",
        ha="center",
        fontsize=9,
        color="#4d4d4d",
    )
    ax.set_xticks(YEARS)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False, loc="best")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

print(values.to_string(index=False))
