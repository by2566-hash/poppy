import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
YEARS = range(2013, 2026)


def main():
    con = duckdb.connect()
    columns = ["crash_date", "number_of_persons_killed", *VEHICLE_COLUMNS]
    con.execute(
        "CREATE VIEW crashes AS SELECT " + ", ".join(columns) + f" FROM read_parquet('{DATA.as_posix()}')"
    )
    truck_match = " OR ".join(
        f"lower(trim(coalesce(CAST({col} AS VARCHAR), ''))) LIKE '%truck%'" for col in VEHICLE_COLUMNS
    )
    rows = con.execute(
        f"""
        SELECT year(crash_date)::INTEGER AS year,
               count(*) FILTER (WHERE ({truck_match}))::INTEGER AS truck_coded_crashes,
               count(*) FILTER (WHERE ({truck_match}) AND number_of_persons_killed IS NOT NULL)::INTEGER AS classifiable_truck_crashes,
               count(*) FILTER (WHERE ({truck_match}) AND number_of_persons_killed > 0)::INTEGER AS fatal_truck_crashes
        FROM crashes
        WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
        GROUP BY year
        ORDER BY year
        """
    ).fetchall()
    by_year = {int(year): (int(truck), int(classifiable), int(fatal)) for year, truck, classifiable, fatal in rows}
    data = []
    for year in YEARS:
        truck, classifiable, fatal = by_year[year]
        data.append(
            {
                "year": year,
                "fatal_truck_crashes": fatal,
                "truck_coded_crashes": truck,
                "classifiable_truck_crashes": classifiable,
                "fatal_share_percent": 100 * fatal / classifiable if classifiable else None,
            }
        )

    with (OUT / "values_1.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["year", "fatal_truck_crashes", "truck_coded_crashes", "classifiable_truck_crashes"])
        writer.writeheader()
        for row in data:
            writer.writerow({key: row[key] for key in writer.fieldnames})

    with (OUT / "values_2.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["year", "fatal_truck_crashes", "classifiable_truck_crashes", "fatal_share_percent"])
        writer.writeheader()
        for row in data:
            writer.writerow({key: row[key] for key in writer.fieldnames})

    years = [row["year"] for row in data]
    fig, ax = plt.subplots(figsize=(10, 5.7))
    ax.bar(years, [row["fatal_truck_crashes"] for row in data], color="#2f6690", width=0.75)
    ax.set_title(
        "Annual count of fatal crashes with an explicit TRUCK code\n"
        "NYC police-reported crash rows, complete years 2013–2025",
        loc="left",
        fontsize=14,
        weight="bold",
        pad=16,
    )
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Crashes with ≥1 reported death")
    ax.set_xticks(years)
    ax.tick_params(axis="x", rotation=45)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(
        0.12,
        0.015,
        "Limitation: only vehicle-type entries containing ‘TRUCK’ are identified; this is not exposure-adjusted.",
        fontsize=9,
        color="#444444",
    )
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 5.7))
    ax.plot(years, [row["fatal_share_percent"] for row in data], color="#b24c32", marker="o", linewidth=2.2)
    ax.set_title(
        "Annual share of classifiable truck-coded crashes with a death\n"
        "NYC police-reported truck-coded crash rows, complete years 2013–2025",
        loc="left",
        fontsize=14,
        weight="bold",
        pad=16,
    )
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Truck-coded crashes with ≥1 death (%)")
    ax.set_xticks(years)
    ax.tick_params(axis="x", rotation=45)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(
        0.12,
        0.015,
        "Limitation: explicit TRUCK text only; denominator is reported crashes, not truck exposure.",
        fontsize=9,
        color="#444444",
    )
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
