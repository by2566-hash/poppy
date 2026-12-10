from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


DATA = "data/crashes.parquet"
OUT = Path("out")
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
TARGET = "driver inattention/distraction"
UNUSABLE = ["", "unknown", "unspecified", "not known", "not stated", "n/a", "na", "none", "1", "80"]
YEARS = (2013, 2025)


def yearly_data():
    con = duckdb.connect()
    factor_exprs = [
        f"lower(trim(coalesce({col}, ''))) = '{TARGET}' AS target_{i}"
        for i, col in enumerate(FACTORS, start=1)
    ]
    usable_exprs = [
        f"lower(trim(coalesce({col}, ''))) NOT IN ({', '.join(repr(v) for v in UNUSABLE)}) AS usable_{i}"
        for i, col in enumerate(FACTORS, start=1)
    ]
    target_any = " OR ".join(f"target_{i}" for i in range(1, 6))
    usable_any = " OR ".join(f"usable_{i}" for i in range(1, 6))
    query = f"""
        WITH flagged AS (
            SELECT
                EXTRACT(year FROM crash_date)::INT AS year,
                {', '.join(factor_exprs)},
                {', '.join(usable_exprs)}
            FROM read_parquet(?)
            WHERE crash_date >= DATE '2013-01-01'
              AND crash_date < DATE '2026-01-01'
        ),
        classified AS (
            SELECT year, ({target_any}) AS target,
                   ({usable_any}) AS has_usable_factor
            FROM flagged
        )
        SELECT year,
               COUNT(*)::BIGINT AS all_crash_rows,
               COUNT(*) FILTER (WHERE target)::BIGINT AS distraction_crashes,
               COUNT(*) FILTER (WHERE has_usable_factor)::BIGINT AS usable_factor_crashes,
               COUNT(*) FILTER (WHERE target AND has_usable_factor)::BIGINT AS distraction_crashes_with_usable_factor
        FROM classified
        GROUP BY year ORDER BY year
    """
    return con.execute(query, [DATA]).df()


def save_chart(df, option_id, title, subtitle, y_label, column, percent=False):
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.plot(df["year"], df[column], marker="o", linewidth=2.2, color="#176B87")
    ax.set_xticks(df["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.set_ylabel(y_label)
    ax.set_xlabel("Crash year")
    ax.grid(axis="y", alpha=0.25)
    if percent:
        ax.set_ylim(bottom=0)
    fig.suptitle(title, x=0.08, y=0.98, ha="left", fontsize=14, fontweight="bold")
    ax.set_title(subtitle, loc="left", fontsize=9, color="#555555", pad=12)
    fig.tight_layout(rect=[0, 0.08, 1, 0.91])
    fig.text(0.08, 0.025, "Source: NYC police-reported motor vehicle crashes; complete years 2013–2025.", fontsize=8, color="#555555")
    fig.savefig(OUT / f"option_{option_id}.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def main():
    df = yearly_data()

    values1 = df[["year", "distraction_crashes", "all_crash_rows"]].copy()
    values1["measure"] = values1["distraction_crashes"]
    values1.to_csv(OUT / "values_1.csv", index=False)
    save_chart(
        values1,
        1,
        "Recorded Driver Inattention/Distraction crash count",
        "NYC police-reported crashes; each crash counted once if any vehicle factor has this label. Factor reporting varies by year.",
        "Crashes",
        "measure",
    )

    values2 = df[["year", "distraction_crashes", "all_crash_rows"]].copy()
    values2["measure_percent"] = 100 * values2["distraction_crashes"] / values2["all_crash_rows"]
    values2.to_csv(OUT / "values_2.csv", index=False)
    save_chart(
        values2,
        2,
        "Share of all NYC police-reported crashes with recorded distraction",
        "Driver Inattention/Distraction in any of five vehicle-factor fields; missing factors remain in the denominator. Recording varies by year.",
        "Crashes with recorded factor (%)",
        "measure_percent",
        percent=True,
    )

    values3 = df[["year", "distraction_crashes_with_usable_factor", "usable_factor_crashes"]].copy()
    values3 = values3.rename(columns={
        "distraction_crashes_with_usable_factor": "distraction_crashes",
        "usable_factor_crashes": "usable_factor_crash_rows",
    })
    values3["measure_percent"] = 100 * values3["distraction_crashes"] / values3["usable_factor_crash_rows"]
    values3.to_csv(OUT / "values_3.csv", index=False)
    save_chart(
        values3,
        3,
        "Share of crashes with a usable factor that recorded distraction",
        "NYC police-reported crashes; denominator requires at least one usable factor. Factor completeness varies by year.",
        "Crashes with recorded factor (%)",
        "measure_percent",
        percent=True,
    )


if __name__ == "__main__":
    main()
