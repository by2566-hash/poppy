from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
DATE_FILTER = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN_TOKENS = "'unknown', 'not reported', 'not applicable', 'n/a', 'none', 'unspecified'"


def main():
    con = duckdb.connect()

    # Option 1: one dated police-reported crash row per count.
    yearly_counts = con.execute(
        f"""
        SELECT year(crash_date) AS year, count(*) AS crash_rows
        FROM read_parquet(?)
        WHERE {DATE_FILTER}
        GROUP BY year
        ORDER BY year
        """,
        [str(PARQUET)],
    ).df()
    yearly_counts.to_csv(OUT / "values_1.csv", index=False)

    fig, ax = plt.subplots(figsize=(10, 5.6))
    ax.plot(yearly_counts["year"], yearly_counts["crash_rows"], marker="o", linewidth=2, color="#176B87")
    ax.set_title("Police-reported NYC motor vehicle crashes per year (count)", pad=24)
    ax.text(
        0.5,
        1.015,
        "Population: all dated NYC crash records, 2013–2025",
        transform=ax.transAxes,
        ha="center",
        va="bottom",
        fontsize=9,
        color="#444444",
    )
    ax.set_xlabel("Calendar year")
    ax.set_ylabel("Police-reported crashes (rows)")
    ax.set_xticks(yearly_counts["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    fig.text(
        0.5,
        0.015,
        "Limitation: crash counts are not crash risk; weather and travel exposure are unavailable.",
        ha="center",
        fontsize=9,
        color="#444444",
    )
    fig.tight_layout(rect=(0, 0.06, 1, 0.95))
    fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # A factor is usable unless it is NULL, blank, or one of the plan's unknown/default labels.
    usable_terms = [
        f"(coalesce(trim({column}), '') <> '' AND lower(trim(coalesce({column}, ''))) NOT IN ({UNKNOWN_TOKENS}))"
        for column in FACTORS
    ]
    usable_any = " OR ".join(usable_terms)
    slippery_any = " OR ".join(
        [f"upper(trim(coalesce({column}, ''))) = 'PAVEMENT SLIPPERY'" for column in FACTORS]
    )
    yearly_factor = con.execute(
        f"""
        SELECT
            year(crash_date) AS year,
            count(*) FILTER (WHERE {usable_any}) AS eligible_crash_rows,
            count(*) FILTER (WHERE ({usable_any}) AND ({slippery_any})) AS pavement_slippery_crash_rows
        FROM read_parquet(?)
        WHERE {DATE_FILTER}
        GROUP BY year
        ORDER BY year
        """,
        [str(PARQUET)],
    ).df()
    yearly_factor["share_pct"] = (
        yearly_factor["pavement_slippery_crash_rows"]
        / yearly_factor["eligible_crash_rows"]
        * 100
    )
    yearly_factor.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

    fig, ax = plt.subplots(figsize=(10, 5.6))
    ax.plot(yearly_factor["year"], yearly_factor["share_pct"], marker="o", linewidth=2, color="#B65C2E")
    ax.set_title("Crashes with a reported 'Pavement Slippery' factor per 100 eligible crashes", pad=24)
    ax.text(
        0.5,
        1.015,
        "Population: dated NYC crashes with ≥1 usable vehicle contributing factor, 2013–2025",
        transform=ax.transAxes,
        ha="center",
        va="bottom",
        fontsize=9,
        color="#444444",
    )
    ax.set_xlabel("Calendar year")
    ax.set_ylabel("Crashes with factor per 100 eligible crashes (%)")
    ax.set_xticks(yearly_factor["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    fig.text(
        0.5,
        0.015,
        "Limitation: this is not a rain measure or risk rate; 695,002 rows without usable factors are excluded.",
        ha="center",
        fontsize=9,
        color="#444444",
    )
    fig.tight_layout(rect=(0, 0.06, 1, 0.95))
    fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    con.close()


if __name__ == "__main__":
    main()
