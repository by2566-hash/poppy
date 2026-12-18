import json
import os

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


DATA = "data/crashes.parquet"
OUT = "out"
os.makedirs(OUT, exist_ok=True)

# Use truck-specific labels in any of the five reported vehicle-type fields.
# This intentionally avoids treating every van or commercial vehicle as a truck.
truck_pattern = (
    "TRUCK|PICK.?UP|TRACT|DUMP|TANKER|FLAT.?BED|FLAT.?RACK|STAKE|"
    "GARBAGE|REFUSE|MIXER|WRECKER|PLOW|LARGE COM VEH"
)
query = f"""
WITH tagged AS (
    SELECT
        YEAR(crash_date)::INTEGER AS year,
        number_of_persons_killed,
        EXISTS (
            SELECT 1
            FROM UNNEST([
                vehicle_type_code1, vehicle_type_code2, vehicle_type_code3,
                vehicle_type_code4, vehicle_type_code5
            ]) AS v(code)
            WHERE regexp_matches(upper(coalesce(v.code, '')), '{truck_pattern}')
        ) AS truck_involved
    FROM read_parquet('{DATA}')
    WHERE crash_date >= DATE '2017-01-01'
      AND crash_date < DATE '2026-01-01'
)
SELECT
    year,
    COUNT(*) AS all_crashes,
    COUNT(*) FILTER (WHERE truck_involved) AS truck_crashes,
    COUNT(*) FILTER (WHERE number_of_persons_killed > 0) AS fatal_crashes,
    COUNT(*) FILTER (
        WHERE truck_involved AND number_of_persons_killed > 0
    ) AS truck_fatal_crashes
FROM tagged
GROUP BY year
ORDER BY year
"""
df = duckdb.sql(query).df()
df["truck_fatal_share_of_all_fatal_pct"] = (
    100 * df["truck_fatal_crashes"] / df["fatal_crashes"]
)
df["truck_crash_fatality_pct"] = 100 * df["truck_fatal_crashes"] / df["truck_crashes"]

plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})

def save_option(option_id, metric, series, ylabel, title, csv_columns):
    values = df[csv_columns].copy()
    values.to_csv(f"{OUT}/values_{option_id}.csv", index=False, float_format="%.4f")

    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.plot(df["year"], series, color="#2368a2", linewidth=2.3, marker="o", markersize=4)
    ax.set_title(title, loc="left", fontsize=13, weight="bold", pad=12)
    ax.set_xlabel("Calendar year")
    ax.set_ylabel(ylabel)
    ax.set_xticks(df["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", color="#d9dfe5", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.text(
        0, -0.24,
        "Truck-involved = a truck-specific vehicle-type label in any of five fields; complete years 2017–2025, after an apparent label shift around 2016.",
        transform=ax.transAxes, fontsize=8.5, color="#4b5563",
    )
    fig.tight_layout()
    fig.savefig(f"{OUT}/option_{option_id}.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


save_option(
    1, "count", df["truck_fatal_crashes"], "Truck-involved fatal crashes",
    "Fatal crashes involving a coded truck, NYC",
    ["year", "truck_fatal_crashes"],
)
save_option(
    2, "share of fatal crashes", df["truck_fatal_share_of_all_fatal_pct"],
    "Share of all fatal crashes (%)",
    "Truck-involved crashes as a share of all fatal crashes",
    ["year", "truck_fatal_crashes", "fatal_crashes", "truck_fatal_share_of_all_fatal_pct"],
)
save_option(
    3, "fatal crash rate among truck-involved crashes", df["truck_crash_fatality_pct"],
    "Truck-involved crashes with a death (%)",
    "Fatality proportion among truck-involved crashes",
    ["year", "truck_fatal_crashes", "truck_crashes", "truck_crash_fatality_pct"],
)

print(df.to_string(index=False))
