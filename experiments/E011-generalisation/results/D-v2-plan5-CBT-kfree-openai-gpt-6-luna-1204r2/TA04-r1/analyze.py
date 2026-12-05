from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = (ROOT / "data" / "crashes.parquet").as_posix().replace("'", "''")
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
selected = " OR ".join(
    f"upper(trim(coalesce({col}, ''))) = 'DRIVER INATTENTION/DISTRACTION'"
    for col in FACTORS
)
documented = " OR ".join(
    f"(upper(trim(coalesce({col}, ''))) NOT IN ('', 'UNSPECIFIED', 'UNKNOWN', 'NOT KNOWN', 'NOT REPORTED', 'N/A', 'NA', 'NONE', 'NULL') AND NOT regexp_full_match(trim(coalesce({col}, '')), '[0-9]+'))"
    for col in FACTORS
)

con = duckdb.connect()
annual = con.execute(
    f"""
    SELECT year(crash_date)::INTEGER AS year,
           count(*)::BIGINT AS all_crashes,
           count(*) FILTER (WHERE {selected})::BIGINT AS identified_distraction_crashes,
           count(*) FILTER (WHERE {documented})::BIGINT AS crashes_with_documented_factor
    FROM read_parquet('{DATA}')
    WHERE crash_date >= DATE '2017-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year ORDER BY year
    """
).fetchdf()

annual["all_crashes_share_pct"] = 100 * annual["identified_distraction_crashes"] / annual["all_crashes"]
annual["documented_factor_share_pct"] = 100 * annual["identified_distraction_crashes"] / annual["crashes_with_documented_factor"]
annual["all_factors_unavailable"] = annual["all_crashes"] - annual["crashes_with_documented_factor"]
annual["all_factors_unavailable_share_pct"] = 100 * annual["all_factors_unavailable"] / annual["all_crashes"]

plan1 = annual[["year", "identified_distraction_crashes"]].rename(columns={"identified_distraction_crashes": "crashes_with_recorded_driver_inattention_distraction"})
plan2 = annual[["year", "identified_distraction_crashes", "all_crashes", "all_crashes_share_pct"]].rename(columns={
    "identified_distraction_crashes": "crashes_with_recorded_driver_inattention_distraction",
    "all_crashes": "all_crash_rows_denominator",
    "all_crashes_share_pct": "share_pct",
})
plan3 = annual[["year", "identified_distraction_crashes", "crashes_with_documented_factor", "documented_factor_share_pct", "all_factors_unavailable", "all_factors_unavailable_share_pct"]].rename(columns={
    "identified_distraction_crashes": "crashes_with_recorded_driver_inattention_distraction",
    "crashes_with_documented_factor": "crash_rows_with_documented_factor_denominator",
    "documented_factor_share_pct": "share_pct",
    "all_factors_unavailable": "crashes_excluded_all_factors_unavailable",
    "all_factors_unavailable_share_pct": "excluded_share_pct",
})
plan1.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")
plan2.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")
plan3.to_csv(OUT / "values_3.csv", index=False, float_format="%.6f")

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 15,
    "axes.labelsize": 10,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.spines.top": False,
    "axes.spines.right": False,
})

def line_chart(y, ylabel, title, note, path, color, formatter):
    fig, ax = plt.subplots(figsize=(10, 5.8), constrained_layout=True)
    xs = annual["year"].astype(int)
    vals = annual[y]
    ax.plot(xs, vals, color=color, linewidth=2.8, marker="o", markersize=6)
    ax.fill_between(xs, vals, min(0, float(vals.min())), color=color, alpha=0.08)
    ax.set_title(title, loc="left", fontweight="bold", pad=18)
    ax.text(0, 1.02, note, transform=ax.transAxes, ha="left", va="bottom", color="#555555", fontsize=9)
    ax.set_xlabel("Crash year")
    ax.set_ylabel(ylabel)
    ax.set_xticks(xs)
    ax.grid(axis="y", color="#dddddd", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.margins(x=0.04, y=0.18)
    ax.set_ylim(0, float(vals.max()) * 1.18)
    for x, value in zip(xs, vals):
        ax.annotate(formatter(value), (x, value), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=8, color="#333333")
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)

line_chart(
    "identified_distraction_crashes",
    "Crash rows",
    "NYC crashes with recorded Driver Inattention/Distraction, 2017–2025",
    "One crash counted if any of five factor fields has the exact label; reporting is not a direct measure of all distracted driving.",
    OUT / "option_1.png",
    "#1f77b4",
    lambda v: f"{int(v):,}",
)
line_chart(
    "all_crashes_share_pct",
    "Share of all crash rows (%)",
    "Share of all NYC crash rows with recorded Driver Inattention/Distraction, 2017–2025",
    "All crash rows are the denominator; missing/Unspecified factors cannot match, and factor reporting changed across years.",
    OUT / "option_2.png",
    "#d97706",
    lambda v: f"{v:.1f}%",
)
line_chart(
    "documented_factor_share_pct",
    "Share of crashes with a documented factor (%)",
    "Share of factor-documented NYC crashes with recorded Driver Inattention/Distraction, 2017–2025",
    "Excludes rows with no usable value in any factor field; the documented-factor population varies by year.",
    OUT / "option_3.png",
    "#2a8f6a",
    lambda v: f"{v:.1f}%",
)

print(annual.to_string(index=False, formatters={
    "all_crashes_share_pct": "{:.3f}".format,
    "documented_factor_share_pct": "{:.3f}".format,
    "all_factors_unavailable_share_pct": "{:.3f}".format,
}))
