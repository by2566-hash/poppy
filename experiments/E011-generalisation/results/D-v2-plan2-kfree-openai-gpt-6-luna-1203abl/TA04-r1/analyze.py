from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
PARQUET = str(ROOT / "data" / "crashes.parquet")
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = "('', 'unspecified', 'unknown', 'not reported', 'not applicable', 'n/a')"


def unknown(col):
    return f"({col} IS NULL OR lower(trim({col})) IN {UNKNOWN})"


def distraction(col):
    return f"lower(trim(coalesce({col}, ''))) = 'driver inattention/distraction'"


any_distraction = " OR ".join(distraction(col) for col in FACTORS)
any_specified = " OR ".join(f"NOT {unknown(col)}" for col in FACTORS)
conn = duckdb.connect()
conn.execute(
    "CREATE VIEW crashes AS SELECT crash_date, " + ", ".join(FACTORS) +
    f" FROM read_parquet('{PARQUET}')"
)

# Final plan: complete calendar years only. Each crash is counted once, even if
# the distraction category appears in more than one vehicle-factor slot.
base = conn.execute(
    f"""SELECT year(crash_date) AS year,
               count(*) AS all_dated_crashes,
               count(*) FILTER (WHERE ({any_distraction})) AS distraction_coded_crashes,
               count(*) FILTER (WHERE ({any_specified})) AS crashes_with_specified_factor,
               count(*) FILTER (WHERE ({any_distraction}) AND ({any_specified})) AS distraction_coded_with_specified_factor
        FROM crashes
        WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
        GROUP BY year ORDER BY year"""
).fetchdf()

assert base["year"].tolist() == list(range(2013, 2026)), "Expected all complete years 2013-2025"

datasets = {
    1: pd.DataFrame({
        "year": base["year"],
        "distraction_coded_crashes": base["distraction_coded_crashes"],
    }),
    2: pd.DataFrame({
        "year": base["year"],
        "distraction_coded_crashes": base["distraction_coded_crashes"],
        "all_dated_crashes": base["all_dated_crashes"],
    }),
    3: pd.DataFrame({
        "year": base["year"],
        "distraction_coded_crashes": base["distraction_coded_with_specified_factor"],
        "crashes_with_specified_factor": base["crashes_with_specified_factor"],
    }),
}
datasets[2]["share_percent"] = 100 * datasets[2]["distraction_coded_crashes"] / datasets[2]["all_dated_crashes"]
datasets[3]["share_percent"] = (
    100 * datasets[3]["distraction_coded_crashes"] / datasets[3]["crashes_with_specified_factor"]
)

titles = {
    1: "NYC crashes coded for Driver Inattention/Distraction",
    2: "Share of all NYC crashes coded for Driver Inattention/Distraction",
    3: "Share of specified-factor NYC crashes coded for Driver Inattention/Distraction",
}
subtitles = {
    1: "Only explicit police-coded factors count; crashes without that code are not evidence of no distraction. Complete years: 2013–2025.",
    2: "Denominator is all dated crashes; missing/unspecified factor codes remain in it. Complete years: 2013–2025.",
    3: "Denominator requires at least one non-unknown factor; police coding is not a direct measure of behavior. Complete years: 2013–2025.",
}

for option_id, data in datasets.items():
    data.to_csv(OUT / f"values_{option_id}.csv", index=False, float_format="%.6f")
    fig, ax = plt.subplots(figsize=(10, 5.8))
    if option_id == 1:
        ax.plot(data["year"], data["distraction_coded_crashes"], marker="o", linewidth=2, color="#286090")
        ax.set_ylabel("Number of crashes")
    else:
        ax.plot(data["year"], data["share_percent"], marker="o", linewidth=2, color="#286090")
        ax.set_ylabel("Share of crashes (%)")
    ax.set_title(titles[option_id], fontsize=13, pad=34)
    fig.text(0.5, 0.91, subtitles[option_id], ha="center", va="top", fontsize=9, wrap=True)
    ax.set_xlabel("Calendar year")
    ax.set_xticks(data["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout(rect=[0, 0, 1, 0.88])
    fig.savefig(OUT / f"option_{option_id}.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

conn.close()
