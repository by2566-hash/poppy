import re

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


DATA = "./data/crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
PATTERN = re.compile(r"distraction|cell\s*phone|texting", re.IGNORECASE)
YEARS = list(range(2013, 2026))

df = duckdb.query(
    "SELECT crash_date, " + ", ".join(FACTORS) + f" FROM read_parquet('{DATA}')"
).to_df()
df["crash_date"] = pd.to_datetime(df["crash_date"])
df["year"] = df["crash_date"].dt.year
df = df[df["year"].isin(YEARS)].copy()

matches = {}
for col in FACTORS:
    matches[col] = df[col].astype("string").str.contains(PATTERN, na=False)
df["any_distraction_factor"] = pd.concat(matches, axis=1).any(axis=1)
df["primary_distraction_factor"] = matches[FACTORS[0]]

specs = {
    1: {
        "column": "any_distraction_factor",
        "metric_column": "share_percent",
        "metric_label": "Share of crashes (%)",
        "title": "Share of NYC Police-Reported Crashes with an Explicit Distraction-Related Factor",
        "subtitle": "Any of five reported contributing-factor fields; complete years 2013-2025",
        "footnote": "Proxy only: unreported or differently labeled distraction is not captured; factor reporting changed across years.",
        "chart_type": "line chart",
    },
    2: {
        "column": "any_distraction_factor",
        "metric_column": "matching_crash_rows",
        "metric_label": "Crash reports",
        "title": "Count of NYC Police-Reported Crashes with an Explicit Distraction-Related Factor",
        "subtitle": "Any of five reported contributing-factor fields; complete years 2013-2025",
        "footnote": "Proxy only: unreported or differently labeled distraction is not captured; counts also vary with total crash volume.",
        "chart_type": "line chart",
    },
    3: {
        "column": "primary_distraction_factor",
        "metric_column": "share_percent",
        "metric_label": "Share of crashes (%)",
        "title": "Share of NYC Police-Reported Crashes with a Primary Distraction-Related Factor",
        "subtitle": "Primary factor field only; complete years 2013-2025",
        "footnote": "Proxy only: distraction coded only in a later factor field or not reported is not captured.",
        "chart_type": "line chart",
    },
}

for option_id, spec in specs.items():
    rows = []
    for year in YEARS:
        year_df = df[df["year"] == year]
        denominator = len(year_df)
        count = int(year_df[spec["column"]].sum())
        row = {
            "year": year,
            "matching_crash_rows": count,
            "all_crash_rows": denominator,
        }
        if spec["metric_column"] == "share_percent":
            row["share_percent"] = count / denominator * 100
        rows.append(row)
    values = pd.DataFrame(rows)
    values.to_csv(f"./out/values_{option_id}.csv", index=False, float_format="%.6f")

    fig, ax = plt.subplots(figsize=(10, 5.8))
    y = values[spec["metric_column"]]
    ax.plot(values["year"], y, marker="o", linewidth=2.2, color="#176b87")
    ax.set_title(spec["title"], fontsize=13, fontweight="bold", pad=26)
    ax.text(0.5, 1.015, spec["subtitle"], transform=ax.transAxes, ha="center", va="bottom", fontsize=9)
    ax.set_xlabel("Crash year")
    ax.set_ylabel(spec["metric_label"])
    ax.set_xticks(YEARS)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(0.01, 0.015, spec["footnote"], ha="left", va="bottom", fontsize=8, wrap=True)
    fig.tight_layout(rect=(0, 0.07, 1, 0.95))
    fig.savefig(f"./out/option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
