import os

import duckdb
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import PercentFormatter


DATA = os.path.abspath("data/crashes.parquet")
OUT = os.path.abspath("out")
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
known = " OR ".join(
    f"({c} IS NOT NULL AND LOWER(TRIM({c})) NOT IN "
    "('', 'unknown', 'unspecified', 'not known', 'not reported', 'n/a', 'na', 'missing', 'null'))"
    for c in FACTORS
)
speed = " OR ".join(f"LOWER(TRIM({c})) = 'unsafe speed'" for c in FACTORS)
factor_select = ", ".join(FACTORS)
conn = duckdb.connect()
conn.execute("SET threads=4")
conn.execute(
    "CREATE VIEW crashes AS SELECT crash_date, "
    + factor_select
    + ", number_of_persons_injured FROM read_parquet('"
    + DATA
    + "')"
)

base = f"crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' AND ({known})"
annual = conn.execute(
    f"""
    SELECT YEAR(crash_date) AS year,
           COUNT(*) AS eligible_crashes,
           COUNT(*) FILTER (WHERE {speed}) AS unsafe_speed_crashes,
           COUNT(*) FILTER (WHERE ({speed}) AND number_of_persons_injured IS NOT NULL) AS speed_crashes_with_injury_count,
           SUM(number_of_persons_injured) FILTER (WHERE ({speed}) AND number_of_persons_injured IS NOT NULL) AS injured_persons_in_speed_recorded_crashes
    FROM crashes
    WHERE {base}
    GROUP BY YEAR(crash_date)
    ORDER BY year
    """
).df()
annual["share_speed_recorded"] = annual["unsafe_speed_crashes"] / annual["eligible_crashes"]
annual["share_speed_recorded_pct"] = annual["share_speed_recorded"] * 100
annual.to_csv(os.path.join(OUT, "analysis_annual.csv"), index=False)

outputs = [
    {
        "id": 1,
        "value": "unsafe_speed_crashes",
        "ylabel": "Crash rows",
        "title": "Crashes listing Unsafe Speed, 2013–2025",
        "note": "Only crashes with a known contributing factor; police-recorded factor is not proof of speeding or causation.",
        "csv_columns": ["year", "unsafe_speed_crashes", "eligible_crashes"],
        "label": "Crashes listing Unsafe Speed",
    },
    {
        "id": 2,
        "value": "share_speed_recorded_pct",
        "ylabel": "Share of eligible crashes (%)",
        "title": "Share of crashes listing Unsafe Speed, 2013–2025",
        "note": "Denominator: crashes with any known factor; this recorded category does not prove speeding or causation.",
        "csv_columns": ["year", "share_speed_recorded_pct", "unsafe_speed_crashes", "eligible_crashes"],
        "label": "Share listing Unsafe Speed",
    },
    {
        "id": 3,
        "value": "injured_persons_in_speed_recorded_crashes",
        "ylabel": "Persons reported injured",
        "title": "Injuries in crashes listing Unsafe Speed, 2013–2025",
        "note": "Sum of reported injured persons in speed-recorded crashes; association is not proof of cause.",
        "csv_columns": ["year", "injured_persons_in_speed_recorded_crashes", "speed_crashes_with_injury_count"],
        "label": "Persons injured in speed-recorded crashes",
    },
]

for spec in outputs:
    data = annual[spec["csv_columns"]].copy()
    data.to_csv(os.path.join(OUT, f"values_{spec['id']}.csv"), index=False)

    fig, ax = plt.subplots(figsize=(10, 5.8))
    y = annual[spec["value"]]
    ax.plot(annual["year"], y, color="#b33a3a", marker="o", linewidth=2.2, markersize=5)
    ax.set_xticks(annual["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.set_ylabel(spec["ylabel"])
    ax.set_xlabel("Crash year")
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle(spec["title"], fontsize=15, fontweight="bold", y=0.97)
    ax.set_title("NYC police-reported crashes with at least one known contributing-factor entry", fontsize=10, pad=12)
    if spec["id"] == 2:
        ax.set_ylim(bottom=0)
        ax.yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=1))
    fig.text(0.5, 0.015, spec["note"], ha="center", va="bottom", fontsize=8.5, wrap=True)
    fig.tight_layout(rect=(0.02, 0.07, 0.98, 0.93))
    fig.savefig(os.path.join(OUT, f"option_{spec['id']}.png"), dpi=180, bbox_inches="tight")
    plt.close(fig)

print(annual.to_string(index=False))
