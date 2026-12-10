from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
TYPE_MATCH = " OR ".join(
    f"upper(trim(coalesce(\"{column}\", ''))) = 'MOTORCYCLE'"
    for column in TYPE_COLUMNS
)


def open_connection(include_injuries=False):
    con = duckdb.connect()
    fields = ["crash_date", *TYPE_COLUMNS]
    if include_injuries:
        fields.append("number_of_persons_injured")
    projection = ", ".join(f'"{field}"' for field in fields)
    con.execute(
        f"CREATE TEMP VIEW planned_rows AS SELECT {projection} "
        f"FROM read_parquet('{DATA.as_posix()}')"
    )
    return con


def save_count_chart():
    con = open_connection()
    result = con.execute(
        f"SELECT year(crash_date) AS year, count(*) AS motorcycle_crashes "
        f"FROM planned_rows WHERE year(crash_date) BETWEEN 2013 AND 2025 "
        f"AND ({TYPE_MATCH}) GROUP BY year ORDER BY year"
    ).fetchdf()
    result.to_csv(OUT / "values_1.csv", index=False)

    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    ax.plot(result["year"], result["motorcycle_crashes"], marker="o", linewidth=2.4, color="#176B87")
    ax.set_title("Annual count of NYC police-reported crashes with a recorded motorcycle", loc="left", fontsize=14, weight="bold", pad=26)
    ax.text(0, 1.02, "Complete calendar years 2013–2025 | any vehicle slot coded MOTORCYCLE",
            transform=ax.transAxes, fontsize=9, color="#444444", va="bottom")
    ax.text(0, -0.19, "Limitation: police-reported crashes only; exact vehicle-type coding required; no travel-exposure adjustment. Partial 2012 and 2026 excluded.",
            transform=ax.transAxes, fontsize=8.5, color="#555555", va="top")
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Crash rows")
    ax.set_xticks(result["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    con.close()


def save_injury_average_chart():
    con = open_connection(include_injuries=True)
    result = con.execute(
        f"SELECT year(crash_date) AS year, count(*) AS motorcycle_crash_rows, "
        f"sum(number_of_persons_injured) AS injured_people, "
        f"sum(number_of_persons_injured) / count(*)::DOUBLE AS injured_people_per_crash "
        f"FROM planned_rows WHERE year(crash_date) BETWEEN 2013 AND 2025 "
        f"AND ({TYPE_MATCH}) AND number_of_persons_injured IS NOT NULL "
        f"GROUP BY year ORDER BY year"
    ).fetchdf()
    result.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    ax.plot(result["year"], result["injured_people_per_crash"], marker="o", linewidth=2.4, color="#9A4D00")
    ax.set_title("Average injured people per NYC crash with a recorded motorcycle", loc="left", fontsize=14, weight="bold", pad=26)
    ax.text(0, 1.02, "Complete calendar years 2013–2025 | all crash participants; zero-injury crashes included",
            transform=ax.transAxes, fontsize=9, color="#444444", va="bottom")
    ax.text(0, -0.19, "Limitation: injuries are not identified by road-user type; denominator is recorded motorcycle-crash rows, not trips or miles. Partial years excluded.",
            transform=ax.transAxes, fontsize=8.5, color="#555555", va="top")
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Injured people per crash")
    ax.set_xticks(result["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    con.close()


save_count_chart()
save_injury_average_chart()
