from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


DATA = "data/crashes.parquet"
OUT = Path("out")


def fetch_yearly() -> pd.DataFrame:
    return duckdb.sql(
        f"""
        SELECT
            year(crash_date)::INTEGER AS year,
            CASE upper(trim(borough))
                WHEN 'BRONX' THEN 'Bronx'
                WHEN 'MANHATTAN' THEN 'Manhattan'
            END AS borough,
            count(*)::BIGINT AS crashes,
            sum(number_of_motorist_injured)::BIGINT AS motorist_injuries,
            count(*) FILTER (WHERE number_of_motorist_injured > 0)::BIGINT
                AS crashes_with_motorist_injury
        FROM read_parquet('{DATA}')
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
          AND upper(trim(borough)) IN ('BRONX', 'MANHATTAN')
          AND number_of_motorist_injured IS NOT NULL
          AND number_of_motorist_injured >= 0
        GROUP BY 1, 2
        ORDER BY 1, 2
        """
    ).df()


def fetch_yearly_deaths() -> pd.DataFrame:
    return duckdb.sql(
        f"""
        SELECT
            year(crash_date)::INTEGER AS year,
            CASE upper(trim(borough))
                WHEN 'BRONX' THEN 'Bronx'
                WHEN 'MANHATTAN' THEN 'Manhattan'
            END AS borough,
            count(*)::BIGINT AS crashes,
            sum(number_of_motorist_killed)::BIGINT AS motorist_deaths
        FROM read_parquet('{DATA}')
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
          AND upper(trim(borough)) IN ('BRONX', 'MANHATTAN')
          AND number_of_motorist_killed IS NOT NULL
          AND number_of_motorist_killed >= 0
        GROUP BY 1, 2
        ORDER BY 1, 2
        """
    ).df()


def plot_option(values: pd.DataFrame, metric_col: str, ylabel: str,
                title: str, subtitle: str, filename: str) -> None:
    fig, ax = plt.subplots(figsize=(10, 5.8))
    colors = {"Bronx": "#d95f02", "Manhattan": "#1b75bc"}
    for borough in ("Bronx", "Manhattan"):
        subset = values.loc[values["borough"] == borough]
        ax.plot(subset["year"], subset[metric_col], marker="o", linewidth=2.2,
                markersize=4, color=colors[borough], label=borough)
    ax.set_title(title, fontsize=14, weight="bold", loc="left", pad=28)
    ax.text(0, 1.015, subtitle, transform=ax.transAxes, fontsize=9.5, va="bottom")
    ax.set_xlabel("Crash year")
    ax.set_ylabel(ylabel)
    ax.set_xticks(sorted(values["year"].unique()))
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(title="Borough", frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / filename, dpi=180, bbox_inches="tight")
    plt.close(fig)


yearly = fetch_yearly()
yearly["motorist_injuries_per_100_crashes"] = yearly["motorist_injuries"] / yearly["crashes"] * 100
yearly["crashes_with_motorist_injury_pct"] = yearly["crashes_with_motorist_injury"] / yearly["crashes"] * 100

option_1 = yearly[["year", "borough", "crashes", "motorist_injuries", "motorist_injuries_per_100_crashes"]]
option_1.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")
plot_option(
    option_1, "motorist_injuries_per_100_crashes", "Motorist injuries per 100 crashes",
    "Motorist injuries per 100 police-reported crashes\nBronx and Manhattan, 2013–2025",
    "Motorists include motor-vehicle occupants, not drivers alone; crashes with missing borough are excluded.",
    "option_1.png",
)

option_2 = yearly[["year", "borough", "crashes", "crashes_with_motorist_injury", "crashes_with_motorist_injury_pct"]]
option_2.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")
plot_option(
    option_2, "crashes_with_motorist_injury_pct", "Crashes with motorist injury (%)",
    "Share of police-reported crashes with motorist injury\nBronx and Manhattan, 2013–2025",
    "Motorist means any motor-vehicle occupant; crashes with missing borough are excluded.",
    "option_2.png",
)

yearly_deaths = fetch_yearly_deaths()
yearly_deaths["motorist_deaths_per_100000_crashes"] = yearly_deaths["motorist_deaths"] / yearly_deaths["crashes"] * 100000
option_3 = yearly_deaths[["year", "borough", "crashes", "motorist_deaths", "motorist_deaths_per_100000_crashes"]]
option_3.to_csv(OUT / "values_3.csv", index=False, float_format="%.6f")
plot_option(
    option_3, "motorist_deaths_per_100000_crashes", "Motorist deaths per 100,000 crashes",
    "Motorist deaths per 100,000 police-reported crashes\nBronx and Manhattan, 2013–2025",
    "Motorists include motor-vehicle occupants, not drivers alone; annual counts can be small.",
    "option_3.png",
)
