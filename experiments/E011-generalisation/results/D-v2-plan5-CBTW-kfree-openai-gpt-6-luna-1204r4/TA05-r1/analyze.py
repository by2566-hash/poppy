from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
SUV_MATCH = "UPPER(TRIM(COALESCE({col}, ''))) = 'STATION WAGON/SPORT UTILITY VEHICLE'"
CAR_MATCH = "UPPER(TRIM(COALESCE({col}, ''))) IN ('SEDAN', '4 DR SEDAN', '2 DR SEDAN')"
SLOTS = [f"vehicle_type_code{i}" for i in range(1, 6)]


def any_slot(template):
    return "(" + " OR ".join(template.format(col=col) for col in SLOTS) + ")"


def main():
    con = duckdb.connect()
    con.execute("SET preserve_insertion_order = true")
    suv = any_slot(SUV_MATCH)
    car = any_slot(CAR_MATCH)
    outcome_complete = (
        "number_of_persons_injured IS NOT NULL "
        "AND number_of_persons_killed IS NOT NULL"
    )
    pieces = []
    for label, matcher in [
        ("SUV / station wagon", suv),
        ("Regular car (sedan)", car),
    ]:
        pieces.append(
            f"SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year, '{label}' AS vehicle_group, "
            f"COUNT(*) AS eligible_crashes, "
            f"SUM(number_of_persons_injured)::BIGINT AS persons_injured, "
            f"SUM(number_of_persons_killed)::BIGINT AS persons_killed, "
            f"SUM(number_of_persons_injured + number_of_persons_killed)::BIGINT AS persons_harmed, "
            f"COUNT(*) FILTER (WHERE number_of_persons_injured > 0 OR number_of_persons_killed > 0) AS harmful_crashes "
            f"FROM read_parquet('{PARQUET.as_posix()}') "
            f"WHERE crash_date >= DATE '2017-01-01' AND crash_date < DATE '2026-01-01' "
            f"AND {matcher} AND {outcome_complete} GROUP BY year"
        )
    values = con.execute(" UNION ALL ".join(pieces) + " ORDER BY year, vehicle_group").df()
    values["persons_per_1000_crashes"] = values["persons_harmed"] / values["eligible_crashes"] * 1000
    values["harmful_crash_share"] = values["harmful_crashes"] / values["eligible_crashes"]

    def save_chart(filename, metric, title, ylabel, footnote, percent=False):
        fig, ax = plt.subplots(figsize=(10.5, 6.1), constrained_layout=True)
        for group, frame in values.groupby("vehicle_group", sort=False):
            y = frame[metric] * (100 if percent else 1)
            ax.plot(frame["year"], y, marker="o", linewidth=2.2, markersize=5, label=group)
        ax.set_title(title, fontsize=14, weight="bold", pad=18)
        ax.set_xlabel("Crash year")
        ax.set_ylabel(ylabel)
        ax.set_xticks(sorted(values["year"].unique()))
        ax.grid(axis="y", alpha=0.28)
        ax.legend(frameon=False)
        fig.text(0.5, -0.015, footnote, ha="center", va="top", fontsize=9, wrap=True)
        fig.savefig(OUT / filename, dpi=180, bbox_inches="tight")
        plt.close(fig)

    values.to_csv(OUT / "values_1.csv", index=False)
    values.to_csv(OUT / "values_2.csv", index=False)
    save_chart(
        "option_1.png",
        "persons_per_1000_crashes",
        "Reported persons injured or killed per 1,000 NYC crashes\nwith a coded vehicle, 2017–2025",
        "Persons injured or killed per 1,000 crashes",
        "SUV category combines station wagons and SUVs; harm counts are whole-crash totals, not vehicle-specific.",
    )
    save_chart(
        "option_2.png",
        "harmful_crash_share",
        "Share of NYC crashes with any reported injury or death\nby coded vehicle group, 2017–2025",
        "Crashes with injury or death (%)",
        "SUV category combines station wagons and SUVs; crash outcomes cannot be assigned to a vehicle, and groups can overlap.",
        percent=True,
    )


if __name__ == "__main__":
    main()
