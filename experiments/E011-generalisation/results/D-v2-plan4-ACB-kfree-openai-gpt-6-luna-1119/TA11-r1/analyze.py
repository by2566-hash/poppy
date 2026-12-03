from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
conn = duckdb.connect()

base = conn.execute(
    """
    SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
           CASE UPPER(TRIM(borough))
             WHEN 'BRONX' THEN 'Bronx'
             WHEN 'BROOKLYN' THEN 'Brooklyn'
             WHEN 'MANHATTAN' THEN 'Manhattan'
             WHEN 'QUEENS' THEN 'Queens'
             WHEN 'STATEN ISLAND' THEN 'Staten Island'
             ELSE 'Unspecified'
           END AS borough,
           number_of_persons_injured AS injured,
           number_of_persons_killed AS killed
    FROM read_parquet(?)
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    """,
    [str(DATA)],
).df()

borough_order = ["Bronx", "Brooklyn", "Manhattan", "Queens", "Staten Island", "Unspecified"]
plot_specs = {
    1: {
        "eligible": base["injured"].notna() & base["killed"].notna(),
        "event": lambda frame: (frame["injured"] + frame["killed"]) > 0,
        "metric_name": "Crash records with at least one person injured or killed",
        "metric_label": "Share of crash records (%)",
        "title": "Share of reported crashes with injury or death",
        "population_title": "Eligible NYC police-reported crashes, 2013–2025",
        "footer": "Complete years only; missing outcome counts excluded; NULL borough = Unspecified. Not exposure-adjusted.",
        "rate": True,
    },
    2: {
        "eligible": base["killed"].notna(),
        "event": lambda frame: frame["killed"] > 0,
        "metric_name": "Crash records with at least one person killed",
        "metric_label": "Share of crash records (%)",
        "title": "Share of reported crashes with a death",
        "population_title": "Eligible NYC police-reported crashes, 2013–2025",
        "footer": "Complete years only; missing death counts excluded; NULL borough = Unspecified. Not exposure-adjusted.",
        "rate": True,
    },
    3: {
        "eligible": base["injured"].notna() & base["killed"].notna(),
        "metric_name": "People injured plus killed per reported crash",
        "metric_label": "People harmed per crash",
        "title": "Mean people injured or killed per reported crash",
        "population_title": "Eligible NYC police-reported crashes, 2013–2025",
        "footer": "Complete years only; missing outcome counts excluded; NULL borough = Unspecified. Not exposure-adjusted.",
        "rate": False,
    },
}


for option_id, spec in plot_specs.items():
    included = base.loc[spec["eligible"]].copy()
    if option_id in (1, 2):
        included["event"] = spec["event"](included).astype(int)
        summary = included.groupby("borough", as_index=False).agg(
            numerator=("event", "sum"), denominator=("event", "size")
        )
        summary["metric"] = 100 * summary["numerator"] / summary["denominator"]
    else:
        included["harmed"] = included["injured"] + included["killed"]
        summary = included.groupby("borough", as_index=False).agg(
            numerator=("harmed", "sum"), denominator=("harmed", "size")
        )
        summary["metric"] = summary["numerator"] / summary["denominator"]
    summary["borough"] = pd.Categorical(summary["borough"], borough_order, ordered=True)
    summary = summary.sort_values("borough").reset_index(drop=True)
    summary["borough"] = summary["borough"].astype(str)
    summary["metric_name"] = spec["metric_name"]
    summary["metric_label"] = spec["metric_label"]
    summary.to_csv(OUT / f"values_{option_id}.csv", index=False)

    fig, ax = plt.subplots(figsize=(10, 5.8))
    bars = ax.barh(summary["borough"], summary["metric"], color="#356C9A")
    ax.invert_yaxis()
    ax.set_xlabel(spec["metric_label"])
    ax.set_title(f"{spec['title']}\n{spec['population_title']}", loc="left", fontsize=14, weight="bold", pad=18)
    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)
    if spec["rate"]:
        ax.set_xlim(0, max(summary["metric"]) * 1.17)
        for bar, value in zip(bars, summary["metric"]):
            ax.text(value, bar.get_y() + bar.get_height() / 2, f"  {value:.2f}%", va="center", fontsize=9)
    else:
        ax.set_xlim(0, max(summary["metric"]) * 1.17)
        for bar, value in zip(bars, summary["metric"]):
            ax.text(value, bar.get_y() + bar.get_height() / 2, f"  {value:.3f}", va="center", fontsize=9)
    fig.text(0.01, 0.015, spec["footer"], ha="left", fontsize=8, color="#444444")
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
