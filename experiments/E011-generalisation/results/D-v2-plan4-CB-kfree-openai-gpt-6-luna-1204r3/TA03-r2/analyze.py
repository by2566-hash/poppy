from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
FACTOR_COLUMNS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
speed_condition = " OR ".join(
    f"LOWER(TRIM(COALESCE({column}, ''))) = 'unsafe speed'"
    for column in FACTOR_COLUMNS
)
unknown_values = "('', 'unspecified', 'unknown', 'not known', 'not reported', 'n/a', 'na', 'none', 'null', 'missing')"
usable_condition = " OR ".join(
    f"(LOWER(TRIM(COALESCE({column}, ''))) NOT IN {unknown_values} "
    f"AND NOT REGEXP_MATCHES(LOWER(TRIM(COALESCE({column}, ''))), '^[+-]?([0-9]+([.][0-9]*)?|[.][0-9]+)$'))"
    for column in FACTOR_COLUMNS
)


def main():
    con = duckdb.connect()
    query = f"""
        SELECT YEAR(crash_date) AS year,
               COUNT(*) AS all_crashes,
               COUNT(*) FILTER (WHERE {usable_condition}) AS usable_factor_crashes,
               COUNT(*) FILTER (WHERE {speed_condition}) AS unsafe_speed_crashes
        FROM read_parquet('{DATA.as_posix()}')
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
        GROUP BY year
        ORDER BY year
    """
    values = con.execute(query).df()
    con.close()
    values["unsafe_speed_share_pct"] = 100 * values["unsafe_speed_crashes"] / values["all_crashes"]
    values["usable_factor_share_pct"] = 100 * values["unsafe_speed_crashes"] / values["usable_factor_crashes"]

    # Option 1: count each eligible crash row once if any of the five factor
    # fields contains the exact Unsafe Speed label.
    values[["year", "unsafe_speed_crashes", "all_crashes"]].to_csv(
        OUT / "values_1.csv", index=False
    )
    fig, ax = plt.subplots(figsize=(10, 5.7))
    ax.plot(values["year"], values["unsafe_speed_crashes"], marker="o", linewidth=2.2, color="#b4462d")
    ax.set_title("NYC crashes with Unsafe Speed recorded, 2013–2025", fontsize=15, pad=15)
    ax.set_ylabel("Crash records")
    ax.set_xlabel("Calendar year of crash")
    ax.set_xticks(values["year"])
    ax.grid(axis="y", alpha=0.25)
    fig.text(
        0.01, 0.01,
        "Complete calendar years; one crash counted once if any vehicle factor says Unsafe Speed. "
        "Recorded factor only—not all speeding; 32.6% of 2013–2025 records have no usable factor label.",
        fontsize=8.5, color="#444444",
    )
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # Option 2: annual proportion among all crash rows, retaining rows with
    # missing or unspecified factor information in the denominator.
    values[["year", "unsafe_speed_crashes", "all_crashes", "unsafe_speed_share_pct"]].to_csv(
        OUT / "values_2.csv", index=False
    )
    fig, ax = plt.subplots(figsize=(10, 5.7))
    ax.plot(values["year"], values["unsafe_speed_share_pct"], marker="o", linewidth=2.2, color="#286d8e")
    ax.set_title("Share of NYC crash records labeled Unsafe Speed, 2013–2025", fontsize=15, pad=15)
    ax.set_ylabel("Crash records with Unsafe Speed label (%)")
    ax.set_xlabel("Calendar year of crash")
    ax.set_xticks(values["year"])
    ax.grid(axis="y", alpha=0.25)
    fig.text(
        0.01, 0.01,
        "Denominator: all police-reported crashes that year; numerator: exact label in any of five factor fields. "
        "Not speeding prevalence; 32.6% of 2013–2025 records have no usable factor label.",
        fontsize=8.5, color="#444444",
    )
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # Option 3: condition on a usable factor value being present in at least one
    # of the five factor fields; all factor fields missing/unknown/default/invalid
    # rows are excluded from both the share numerator and denominator.
    values[["year", "unsafe_speed_crashes", "usable_factor_crashes", "all_crashes", "usable_factor_share_pct"]].to_csv(
        OUT / "values_3.csv", index=False
    )
    fig, ax = plt.subplots(figsize=(10, 5.7))
    ax.plot(values["year"], values["usable_factor_share_pct"], marker="o", linewidth=2.2, color="#6b5b95")
    ax.set_title("Unsafe Speed share among crashes with usable factor data, 2013–2025", fontsize=15, pad=15)
    ax.set_ylabel("Usable-factor crash records with Unsafe Speed label (%)")
    ax.set_xlabel("Calendar year of crash")
    ax.set_xticks(values["year"])
    ax.grid(axis="y", alpha=0.25)
    fig.text(
        0.01, 0.01,
        "Denominator excludes rows with no usable factor in any of five fields. "
        "This is a conditional reported-label share; factor-label coverage changes over time.",
        fontsize=8.5, color="#444444",
    )
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(OUT / "option_3.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
