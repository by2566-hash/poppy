from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
factor_match = " OR ".join(
    f"lower(trim(coalesce({col}, ''))) = 'pavement slippery'"
    for col in FACTORS
)


def main():
    con = duckdb.connect()
    table = f"read_parquet('{PARQUET.as_posix()}')"
    data = con.execute(
        f"SELECT year(crash_date) AS year, count(*) AS all_crashes, "
        f"count(*) FILTER (WHERE {factor_match}) AS pavement_slippery_crashes "
        f"FROM {table} "
        "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' "
        "GROUP BY 1 ORDER BY 1"
    ).df()
    data["share_percent"] = data["pavement_slippery_crashes"] / data["all_crashes"] * 100

    values_1 = data.rename(
        columns={
            "year": "year",
            "all_crashes": "all_reported_crashes",
            "pavement_slippery_crashes": "crashes_with_pavement_slippery_factor",
            "share_percent": "share_percent",
        }
    )
    values_1.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")

    values_2 = data[["year", "pavement_slippery_crashes"]].rename(
        columns={"pavement_slippery_crashes": "qualifying_crash_rows"}
    )
    values_2.to_csv(OUT / "values_2.csv", index=False)

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})

    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    ax.plot(data["year"], data["share_percent"], color="#167D8D", marker="o", linewidth=2.4, markersize=5)
    ax.set_title(
        "Annual share of all reported NYC crashes with a ‘Pavement Slippery’ factor\n"
        "Population: police-reported motor vehicle crashes, 2013–2025",
        loc="left",
        fontsize=13,
        fontweight="bold",
        pad=14,
    )
    ax.set_ylabel("Crashes with factor / all crashes (%)")
    ax.set_xlabel("Crash year")
    ax.set_xticks(data["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", color="#DDE4E7", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.text(
        0,
        -0.27,
        "Limitation: ‘Pavement Slippery’ is not a rain observation; no weather or traffic-exposure denominator is available. "
        "Missing/‘Unspecified’ factors remain in the denominator and cannot match the numerator.",
        transform=ax.transAxes,
        fontsize=8.5,
        color="#4B5960",
        va="top",
        wrap=True,
    )
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    ax.bar(data["year"], data["pavement_slippery_crashes"], color="#D77B32", width=0.72)
    ax.set_title(
        "Annual count of reported NYC crashes with a ‘Pavement Slippery’ factor\n"
        "Population: qualifying police-reported motor vehicle crashes, 2013–2025",
        loc="left",
        fontsize=13,
        fontweight="bold",
        pad=14,
    )
    ax.set_ylabel("Qualifying crash rows")
    ax.set_xlabel("Crash year")
    ax.set_xticks(data["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", color="#DDE4E7", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.text(
        0,
        -0.27,
        "Limitation: this absolute count is not a risk rate; ‘Pavement Slippery’ is not a rain observation, "
        "and no weather or traffic-exposure denominator is available.",
        transform=ax.transAxes,
        fontsize=8.5,
        color="#4B5960",
        va="top",
        wrap=True,
    )
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
