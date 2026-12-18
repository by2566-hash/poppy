from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
YEARS = list(range(2013, 2026))
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
DISTRACTION = [
    "Driver Inattention/Distraction",
    "Texting",
    "Cell Phone (hand-Held)",
    "Cell Phone (hands-free)",
    "Other Electronic Device",
    "Using On Board Navigation Device",
    "Outside Car Distraction",
    "Passenger Distraction",
    "Eating or Drinking",
    "Listening/Using Headphones",
]


def qident(name):
    return '"' + name.replace('"', '""') + '"'


parquet = str(ROOT / "data" / "crashes.parquet").replace("'", "''")
cols = ", ".join(qident(c) for c in FACTORS)
data = duckdb.connect().execute(
    f"SELECT year(crash_date) AS year, {cols} FROM read_parquet('{parquet}') "
    f"WHERE year(crash_date) BETWEEN {YEARS[0]} AND {YEARS[-1]}"
).fetchdf()
selected = [label.casefold() for label in DISTRACTION]
matches = data[FACTORS].apply(
    lambda col: col.astype("string").str.strip().str.casefold().isin(selected)
)
data["distraction_related"] = matches.any(axis=1)
annual = (
    data.groupby("year", as_index=False)
    .agg(
        distraction_related_crashes=("distraction_related", "sum"),
        all_crashes=("distraction_related", "size"),
    )
)
annual["distraction_related_crashes"] = annual["distraction_related_crashes"].astype(int)
annual["share_percent"] = 100 * annual["distraction_related_crashes"] / annual["all_crashes"]

for option_id, metric, value_col, ylabel, title, filename, value_name in [
    (
        1,
        "Annual distinct crash-row count with any explicit distraction-related factor",
        "distraction_related_crashes",
        "Police-reported crash rows",
        "Annual count of NYC police-reported crash rows with an explicit distraction-related factor, 2013–2025",
        "option_1.png",
        "crash_rows_with_distraction_factor",
    ),
    (
        2,
        "Annual percentage of all crash rows with any explicit distraction-related factor",
        "share_percent",
        "Share of all police-reported crash rows (%)",
        "Annual share of all NYC police-reported crash rows with an explicit distraction-related factor, 2013–2025",
        "option_2.png",
        "share_percent",
    ),
]:
    if value_col == "distraction_related_crashes":
        plot_data = annual[["year", "distraction_related_crashes", "all_crashes"]].copy()
        plot_data = plot_data.rename(columns={"distraction_related_crashes": value_name})
    else:
        plot_data = annual[["year", "distraction_related_crashes", "all_crashes", value_col]].copy()
        plot_data = plot_data.rename(columns={value_col: value_name})
    plot_data.insert(1, "metric", metric)
    plot_data.to_csv(OUT / f"values_{option_id}.csv", index=False, float_format="%.6f")

    fig, ax = plt.subplots(figsize=(10.5, 5.7))
    ax.plot(annual["year"], annual[value_col], marker="o", linewidth=2.2, color="#2868a6")
    ax.set_title(title, fontsize=14, pad=16)
    ax.set_xlabel("Calendar year")
    ax.set_ylabel(ylabel)
    ax.set_xticks(YEARS)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", color="#d9dee5", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(
        0.01,
        0.01,
        "Police-reported factor labels are an imperfect proxy; missing/unknown factors are not identified, and reporting changed over time.",
        fontsize=8.5,
        color="#444444",
    )
    fig.tight_layout(rect=(0, 0.055, 1, 1))
    fig.savefig(OUT / filename, dpi=180, bbox_inches="tight")
    plt.close(fig)

print(annual.to_string(index=False, formatters={"share_percent": "{:.3f}".format}))
