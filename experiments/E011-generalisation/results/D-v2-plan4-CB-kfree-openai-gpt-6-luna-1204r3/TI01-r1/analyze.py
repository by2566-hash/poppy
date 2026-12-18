from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]


def group_expression(pattern):
    return " OR ".join(
        f"REGEXP_MATCHES(UPPER(TRIM(CAST({column} AS VARCHAR))), '{pattern}')"
        for column in VEHICLE_COLUMNS
    )


taxi = group_expression(".*TAXI.*")
car = group_expression(".*(PASSENGER[ -]?VEHICLE|SEDAN|STATION WAGON|SPORT UTILITY|\\bSUV\\b).*")
groups = [("Taxi-coded", taxi), ("Passenger-car-coded", car)]
con = duckdb.connect()
rows = []
for group_name, match in groups:
    result = con.execute(
        f"""
        SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
               COUNT(*) FILTER (WHERE number_of_persons_injured IS NOT NULL) AS denominator,
               COUNT(*) FILTER (WHERE number_of_persons_injured > 0) AS crashes_with_injury,
               SUM(number_of_persons_injured) AS persons_injured,
               COUNT(*) FILTER (WHERE number_of_persons_injured IS NULL) AS missing_injury_rows
        FROM read_parquet(?)
        WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
          AND ({match})
        GROUP BY year ORDER BY year
        """,
        [str(DATA)],
    ).fetchall()
    by_year = {year: (denom, injuries, persons, missing) for year, denom, injuries, persons, missing in result}
    for year in range(2013, 2026):
        denominator, crashes_with_injury, persons_injured, missing = by_year.get(year, (0, 0, 0, 0))
        rows.append(
            {
                "year": year,
                "group": group_name,
                "crash_rows_with_injury_count": denominator,
                "crashes_with_any_person_injured": crashes_with_injury,
                "reported_persons_injured": int(persons_injured or 0),
                "rows_excluded_missing_injury_count": missing,
                "share_crashes_with_injury_pct": 100 * crashes_with_injury / denominator if denominator else None,
                "injured_persons_per_100_crashes": 100 * (persons_injured or 0) / denominator if denominator else None,
            }
        )

data = pd.DataFrame(rows)
data.to_csv(OUT / "analysis_base.csv", index=False)

limitations = "Crash-based; no trip/mileage exposure, and vehicle codes do not establish private ownership."
series = ["Taxi-coded", "Passenger-car-coded"]
colors = {"Taxi-coded": "#b45309", "Passenger-car-coded": "#1769aa"}

for option_id, value_column, ylabel, title_metric, value_label in [
    (1, "share_crashes_with_injury_pct", "Crashes with ≥1 person injured (%)", "Share of crashes with at least one person injured", "Injury-crash share"),
    (2, "injured_persons_per_100_crashes", "Reported injured people per 100 crashes", "Reported persons injured per 100 crashes", "Injured people per 100 crashes"),
]:
    values = data[["year", "group", "crash_rows_with_injury_count", "crashes_with_any_person_injured", "reported_persons_injured", "rows_excluded_missing_injury_count", value_column]].copy()
    values = values.rename(columns={value_column: "metric_value"})
    values["metric"] = value_label
    values.to_csv(OUT / f"values_{option_id}.csv", index=False)

    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    for group in series:
        subset = values[values["group"] == group]
        ax.plot(subset["year"], subset["metric_value"], marker="o", markersize=4.5, linewidth=2.2,
                label=group, color=colors[group])
    ax.set_title(f"{title_metric}\nTaxi-coded vs passenger-car-coded crash involvement, NYC, 2013–2025", fontsize=14, pad=14)
    ax.text(0.5, 1.01, limitations, transform=ax.transAxes, ha="center", va="bottom", fontsize=9, color="#444444")
    ax.set_xlabel("Crash year")
    ax.set_ylabel(ylabel)
    ax.set_xticks(range(2013, 2026, 1))
    ax.tick_params(axis="x", labelrotation=45)
    ax.grid(axis="y", color="#d9d9d9", linewidth=0.8)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

print("Wrote annual values and charts for both finalized plans.")
