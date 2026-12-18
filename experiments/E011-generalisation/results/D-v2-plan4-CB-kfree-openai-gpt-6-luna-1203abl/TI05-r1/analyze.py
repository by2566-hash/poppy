from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
GEO = "upper(trim(coalesce(borough, ''))) = 'MANHATTAN' AND latitude >= 40.70 AND latitude <= 40.768"
YEARS = (2024, 2025)


def get_rows(include_injury=False):
    con = duckdb.connect()
    injury_field = ", number_of_persons_injured" if include_injury else ""
    con.execute(
        f"CREATE VIEW crashes AS SELECT crash_date, borough, latitude{injury_field} FROM read_parquet('{DATA.as_posix()}')"
    )
    selection = "year(crash_date) AS year, count(*) AS crash_count"
    if include_injury:
        selection += ", count(*) FILTER (WHERE number_of_persons_injured >= 1) AS injury_crashes"
    result = con.execute(
        f"""SELECT {selection} FROM crashes
            WHERE year(crash_date) IN (2024, 2025) AND {GEO}
            GROUP BY year ORDER BY year"""
    ).df()
    return result


def save_crash_count():
    data = get_rows()
    data.to_csv(OUT / "values_1.csv", index=False)
    fig, ax = plt.subplots(figsize=(7.4, 4.5))
    bars = ax.bar(data["year"].astype(str), data["crash_count"], color=["#4C78A8", "#F58518"], width=0.58)
    ax.bar_label(bars, fmt="%{:.0f}".replace("%", ""), padding=4, fontsize=10)
    ax.set_ylabel("Reported crashes (count)")
    ax.set_xlabel("Calendar year")
    ax.set_title("Police-reported crash count — Manhattan south-of-60th proxy", fontsize=13, pad=27)
    ax.text(
        0.5,
        1.015,
        "Full calendar years; no vehicle-exposure denominator; borough/latitude band approximates the toll zone",
        transform=ax.transAxes,
        ha="center",
        va="bottom",
        fontsize=8.5,
        color="#444444",
    )
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.22)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def save_injury_share():
    data = get_rows(include_injury=True)
    data["eligible_crash_rows"] = data["crash_count"]
    data["injury_crash_share"] = data["injury_crashes"] / data["eligible_crash_rows"]
    data = data[["year", "eligible_crash_rows", "injury_crashes", "injury_crash_share"]]
    data.to_csv(OUT / "values_2.csv", index=False)
    fig, ax = plt.subplots(figsize=(7.4, 4.5))
    heights = data["injury_crash_share"] * 100
    bars = ax.bar(data["year"].astype(str), heights, color=["#4C78A8", "#F58518"], width=0.58)
    ax.bar_label(bars, labels=[f"{v:.1f}%" for v in heights], padding=4, fontsize=10)
    ax.set_ylabel("Crashes with ≥1 injured person (%)")
    ax.set_xlabel("Calendar year")
    ax.set_ylim(0, max(heights) * 1.20)
    ax.set_title("Injury-involved crash share — Manhattan south-of-60th proxy", fontsize=13, pad=27)
    ax.text(
        0.5,
        1.015,
        "Among reported crashes only; no vehicle-exposure denominator; borough/latitude band approximates the toll zone",
        transform=ax.transAxes,
        ha="center",
        va="bottom",
        fontsize=8.5,
        color="#444444",
    )
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.22)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    save_crash_count()
    save_injury_share()
