import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = (ROOT / "data" / "crashes.parquet").as_posix().replace("'", "''")
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
MISSING = [
    "", "unknown", "unspecified", "not specified", "not reported", "missing",
    "n/a", "na", "none", "null", "not applicable", "no data",
]
factor_cols = ", ".join(FACTORS)
speed_expr = " or ".join(f"lower(trim(coalesce({c}, ''))) = 'unsafe speed'" for c in FACTORS)
known_expr = " or ".join(
    f"lower(trim(coalesce({c}, ''))) not in ({', '.join(repr(x) for x in MISSING)})"
    for c in FACTORS
)


def write_csv(path, fieldnames, rows):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main():
    con = duckdb.connect()
    base = f"""from read_parquet('{DATA}')
              where crash_date >= date '2013-01-01'
                and crash_date < date '2026-01-01'"""

    # Option 1: count distinct crash rows with an affirmative Unsafe Speed entry.
    rows1 = con.execute(
        f"""select year(crash_date) as year,
                   count(*) as all_crash_rows,
                   count(*) filter (where {speed_expr}) as unsafe_speed_recorded_crashes
            {base} group by year order by year"""
    ).fetchdf().to_dict("records")
    write_csv(
        OUT / "values_1.csv",
        ["year", "all_crash_rows", "unsafe_speed_recorded_crashes"],
        rows1,
    )
    years1 = [int(r["year"]) for r in rows1]
    counts1 = [int(r["unsafe_speed_recorded_crashes"]) for r in rows1]
    fig, ax = plt.subplots(figsize=(10, 5.6))
    ax.plot(years1, counts1, color="#176B87", marker="o", linewidth=2.5)
    ax.set_title("NYC crashes with ‘Unsafe Speed’ recorded — annual count\nPolice-reported crash rows, 2013–2025", loc="left", weight="bold")
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Crash rows (each crash counted once)")
    ax.set_xticks(years1)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    fig.text(
        0.01, 0.01,
        "At least one of five vehicle contributing-factor fields says Unsafe Speed. Missing/unspecified factors and changing factor-recording practices limit year comparisons.",
        fontsize=8, color="#444444",
    )
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # Option 2: share among crash rows having at least one known factor.
    rows2 = con.execute(
        f"""select year(crash_date) as year,
                   count(*) filter (where {known_expr}) as crashes_with_any_known_factor,
                   count(*) filter (where ({known_expr}) and ({speed_expr})) as unsafe_speed_recorded_crashes
            {base} group by year order by year"""
    ).fetchdf().to_dict("records")
    for r in rows2:
        den = int(r["crashes_with_any_known_factor"])
        num = int(r["unsafe_speed_recorded_crashes"])
        r["crashes_with_any_known_factor"] = den
        r["unsafe_speed_recorded_crashes"] = num
        r["unsafe_speed_share_percent"] = 100 * num / den if den else None
    write_csv(
        OUT / "values_2.csv",
        ["year", "unsafe_speed_recorded_crashes", "crashes_with_any_known_factor", "unsafe_speed_share_percent"],
        rows2,
    )
    years2 = [int(r["year"]) for r in rows2]
    shares2 = [float(r["unsafe_speed_share_percent"]) for r in rows2]
    fig, ax = plt.subplots(figsize=(10, 5.6))
    ax.plot(years2, shares2, color="#B44935", marker="o", linewidth=2.5)
    ax.set_title("Crashes with ‘Unsafe Speed’ recorded — share of factor-documented crashes\nPolice-reported NYC crash rows, 2013–2025", loc="left", weight="bold")
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Share of crashes with ≥1 known factor (%)")
    ax.set_xticks(years2)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    fig.text(
        0.01, 0.01,
        "Known factor means at least one of five fields is neither blank, NULL, Unspecified nor another unknown sentinel. Changing factor recording and denominator eligibility limit comparisons.",
        fontsize=8, color="#444444",
    )
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
