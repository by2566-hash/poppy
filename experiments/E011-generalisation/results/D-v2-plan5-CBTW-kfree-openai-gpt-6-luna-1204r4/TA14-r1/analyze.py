from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
YEAR_FILTER = "year BETWEEN 2013 AND 2025"
TRUCK = " OR ".join(
    f"contains(lower(coalesce(vehicle_type_code{i}, '')), 'truck')" for i in range(1, 6)
)


con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{PARQUET.as_posix()}')")

# Use complete calendar years only. Each row is one crash record. A truck label is
# any of the five recorded vehicle-type values containing the literal word truck.
yearly = con.execute(
    f"""
    WITH prepared AS (
      SELECT *, year(crash_date) AS year,
        ({TRUCK}) AS truck_label,
        (number_of_persons_killed IS NOT NULL AND number_of_persons_killed >= 0) AS death_known
      FROM crashes
    ),
    filtered AS (SELECT * FROM prepared WHERE {YEAR_FILTER})
    SELECT year,
      count(*) AS annual_crash_rows,
      count(*) FILTER (WHERE NOT death_known) AS missing_or_impossible_death_rows,
      count(*) FILTER (WHERE truck_label AND NOT death_known) AS truck_missing_or_impossible_death_rows,
      count(*) FILTER (WHERE truck_label) AS truck_label_crash_rows,
      count(*) FILTER (WHERE death_known AND number_of_persons_killed >= 1 AND truck_label) AS deadly_truck_crashes,
      count(*) FILTER (WHERE truck_label AND death_known AND number_of_persons_killed >= 1) AS deadly_truck_label_crashes
    FROM filtered
    GROUP BY year
    ORDER BY year
    """
).df()

# The truck denominator excludes death fields that cannot classify deadly status.
yearly["eligible_truck_crash_rows"] = (
    yearly["truck_label_crash_rows"] - yearly["truck_missing_or_impossible_death_rows"]
)
yearly["deadly_truck_count"] = yearly["deadly_truck_crashes"]
yearly["deadly_truck_share_of_all_crashes_pct"] = (
    yearly["deadly_truck_crashes"] / yearly["annual_crash_rows"] * 100
)
yearly["deadly_share_among_truck_crashes_pct"] = (
    yearly["deadly_truck_label_crashes"] / yearly["eligible_truck_crash_rows"] * 100
)


def save_chart(data, y_col, title, ylabel, filename, footnote, percent=False):
    fig, ax = plt.subplots(figsize=(10.6, 5.8))
    ax.plot(data["year"], data[y_col], marker="o", linewidth=2.1, markersize=4.5, color="#225ea8")
    ax.set_title(title, loc="left", fontsize=14, fontweight="bold", pad=16)
    ax.set_xlabel("Crash year")
    ax.set_ylabel(ylabel)
    ax.set_xticks(data["year"].astype(int).tolist())
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    if percent:
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{x:.2f}%"))
    fig.text(0.01, 0.012, footnote, ha="left", va="bottom", fontsize=8.2, color="#444444", wrap=True)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(OUT / filename, dpi=180, bbox_inches="tight")
    plt.close(fig)


values1 = yearly[[
    "year", "deadly_truck_count", "annual_crash_rows", "missing_or_impossible_death_rows",
    "truck_label_crash_rows", "truck_missing_or_impossible_death_rows"
]].rename(columns={"deadly_truck_count": "value"})
values1.to_csv(OUT / "values_1.csv", index=False)
save_chart(
    values1, "value",
    "Deadly crashes with a truck label per year\nNYC police-reported crash records, 2013–2025",
    "Crash records (count)", "option_1.png",
    "Deadly = at least one person killed; truck label = any of five vehicle type codes contains ‘truck’. 2012 and 2026 partial years excluded. Type-code recording changed materially in 2015–2016.",
)

values2 = yearly[[
    "year", "deadly_truck_share_of_all_crashes_pct", "deadly_truck_crashes", "annual_crash_rows",
    "missing_or_impossible_death_rows", "truck_label_crash_rows"
]].rename(columns={"deadly_truck_share_of_all_crashes_pct": "value"})
values2.to_csv(OUT / "values_2.csv", index=False)
save_chart(
    values2, "value",
    "Deadly truck-labelled crashes as a share of all crashes\nNYC police-reported crash records, 2013–2025",
    "Share of all crash records", "option_2.png",
    "Numerator: crash has at least one death and a vehicle code containing ‘truck’; denominator: all crash records that year. Truck-code recording changed materially in 2015–2016; the denominator drops sharply in 2020. Partial endpoint years excluded.",
    percent=True,
)

values3 = yearly[[
    "year", "deadly_share_among_truck_crashes_pct", "deadly_truck_label_crashes",
    "eligible_truck_crash_rows", "truck_label_crash_rows", "truck_missing_or_impossible_death_rows"
]].rename(columns={"deadly_share_among_truck_crashes_pct": "value"})
values3.to_csv(OUT / "values_3.csv", index=False)
save_chart(
    values3, "value",
    "Truck-labelled crashes with at least one death\nShare of eligible truck-labelled crashes, NYC 2013–2025",
    "Deadly crash share", "option_3.png",
    "Denominator: truck-labelled crash records with a present, nonnegative death count. Truck means any of five vehicle type codes contains ‘truck’; type-code recording changed materially in 2015–2016. Partial endpoint years excluded.",
    percent=True,
)
