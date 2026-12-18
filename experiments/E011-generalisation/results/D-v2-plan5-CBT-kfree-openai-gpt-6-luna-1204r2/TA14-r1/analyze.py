from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
YEARS = list(range(2016, 2026))

con = duckdb.connect()
selected = ["crash_date", "number_of_persons_killed", *TYPE_COLUMNS]
projection = ", ".join(f'"{column}"' for column in selected)
df = con.execute(
    f"SELECT {projection} FROM read_parquet(?) WHERE EXTRACT(YEAR FROM crash_date) BETWEEN 2016 AND 2025",
    [str(ROOT / "data" / "crashes.parquet")],
).df()
df["year"] = pd.to_datetime(df["crash_date"]).dt.year.astype(int)
type_values = pd.concat([df[column].astype("string").str.strip() for column in TYPE_COLUMNS], axis=1)
truck_matches = type_values.apply(lambda col: col.str.contains("TRUCK", case=False, regex=False, na=False))
pickup_matches = type_values.apply(
    lambda col: col.str.contains(r"\bPICK(?:[\s-]*UP)?[\s-]*TRUCK\b", case=False, regex=True, na=False)
)
df["broad_truck"] = truck_matches.any(axis=1)
df["nonpickup_truck"] = (truck_matches & ~pickup_matches).any(axis=1)
df["outcome_known"] = df["number_of_persons_killed"].notna()
df["fatal"] = df["number_of_persons_killed"].gt(0)


def chart_for(option_id, truck_column, title, y_label, plotted_column, is_share=False):
    population = df[df[truck_column] & df["outcome_known"]]
    annual = population.groupby("year").agg(
        eligible_crash_rows=("fatal", "size"),
        fatal_crash_rows=("fatal", "sum"),
    ).reindex(YEARS, fill_value=0)
    annual.index.name = "year"
    annual["fatal_crash_share"] = annual["fatal_crash_rows"] / annual["eligible_crash_rows"].where(annual["eligible_crash_rows"].ne(0))
    annual["fatal_crash_share_pct"] = annual["fatal_crash_share"] * 100
    values = annual.reset_index()
    values.to_csv(OUT / f"values_{option_id}.csv", index=False)

    fig, ax = plt.subplots(figsize=(10, 5.8))
    series = values[plotted_column]
    ax.plot(values["year"], series, marker="o", linewidth=2.1, color="#176B87")
    ax.set_title(title, fontsize=14, pad=24)
    ax.text(
        0.5,
        1.015,
        "2016–2025 full years; vehicle_type_code2 missing/default share: 21.0% (2019) → 30.3% (2020)",
        transform=ax.transAxes,
        ha="center",
        va="bottom",
        fontsize=9,
        color="#555555",
    )
    ax.set_xlabel("Calendar year")
    ax.set_ylabel(y_label)
    ax.set_xticks(YEARS)
    ax.tick_params(axis="x", rotation=35)
    ax.grid(axis="y", alpha=0.28)
    ax.spines[["top", "right"]].set_visible(False)
    if is_share:
        ax.set_ylim(bottom=0)
        ax.set_ylabel(y_label)
    else:
        ax.set_ylim(bottom=0)
    fig.text(
        0.5,
        0.015,
        "Police-reported crashes; vehicle type is text-coded, and counts are not adjusted for truck traffic or exposure.",
        ha="center",
        fontsize=8.5,
        color="#555555",
    )
    fig.tight_layout(rect=(0, 0.055, 1, 0.96))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    return values


chart_for(
    1,
    "broad_truck",
    "Annual fatal crash count involving truck-coded vehicles (NYC, 2016–2025)",
    "Fatal crash rows",
    "fatal_crash_rows",
)
chart_for(
    2,
    "broad_truck",
    "Share of truck-coded crashes that were fatal (NYC, 2016–2025)",
    "Fatal crash rows / eligible truck crash rows (%)",
    "fatal_crash_share_pct",
    is_share=True,
)
chart_for(
    3,
    "nonpickup_truck",
    "Annual fatal crash count involving non-pickup truck-coded vehicles (NYC, 2016–2025)",
    "Fatal crash rows",
    "fatal_crash_rows",
)
