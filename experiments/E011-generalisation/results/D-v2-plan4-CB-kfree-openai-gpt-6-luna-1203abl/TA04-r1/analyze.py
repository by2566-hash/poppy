from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "crashes.parquet"
FACTOR_COLS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = ("unknown", "unk", "unspecified", "n/a", "na", "none", "not reported", "not known", "not applicable", "missing")
factor_any = " OR ".join(f"coalesce({col}, '') = 'Driver Inattention/Distraction'" for col in FACTOR_COLS)
factor_usable = " OR ".join(
    f"(NULLIF(trim(coalesce({col}, '')), '') IS NOT NULL "
    f"AND lower(trim({col})) NOT IN {UNKNOWN} "
    f"AND NOT regexp_matches(trim({col}), '^[0-9]+$|[[:cntrl:]]'))"
    for col in FACTOR_COLS
)
conn = duckdb.connect()
conn.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{str(DATA).replace(chr(39), chr(39) * 2)}')")
data = conn.execute(
    f"SELECT year(crash_date) AS year, count(*) AS all_crashes, "
    f"count(*) FILTER (WHERE {factor_any}) AS recorded_distraction_crashes, "
    f"count(*) FILTER (WHERE {factor_usable}) AS usable_factor_crashes "
    f"FROM crashes WHERE year(crash_date) BETWEEN 2013 AND 2025 "
    f"GROUP BY 1 ORDER BY 1"
).df()
data["no_usable_factor_crashes"] = data["all_crashes"] - data["usable_factor_crashes"]
data["share_all_crashes"] = data["recorded_distraction_crashes"] / data["all_crashes"]
data["share_usable_factor_crashes"] = data["recorded_distraction_crashes"] / data["usable_factor_crashes"]

plt.rcParams.update({"font.size": 10, "axes.titlesize": 13, "axes.labelsize": 10})
specs = {
    1: {
        "metric": "recorded_distraction_crashes",
        "title": "NYC police-reported crash rows with recorded distraction factor, per year",
        "subtitle": "2013–2025; partial 2012 and 2026 excluded. Factor reporting is not direct behavior measurement.",
        "ylabel": "Crash rows",
        "color": "#2463a6",
        "format": "count",
    },
    2: {
        "metric": "share_all_crashes",
        "title": "Share of all NYC police-reported crashes with a recorded distraction factor",
        "subtitle": "2013–2025; partial 2012 and 2026 excluded. Unknown/missing factor rows remain in denominator.",
        "ylabel": "Share of crash rows",
        "color": "#2c8c70",
        "format": "percent",
    },
    3: {
        "metric": "share_usable_factor_crashes",
        "title": "Share of NYC crashes with usable factor records carrying a distraction factor",
        "subtitle": "2013–2025; partial 2012 and 2026 excluded. Factor-information coverage varies by year.",
        "ylabel": "Share of crashes with usable factor data",
        "color": "#b45a30",
        "format": "percent",
    },
}

for option_id, spec in specs.items():
    fig, ax = plt.subplots(figsize=(10, 5.7))
    x = data["year"]
    y = data[spec["metric"]]
    ax.plot(x, y, marker="o", linewidth=2.4, markersize=5.5, color=spec["color"])
    ax.set_title(spec["title"], loc="left", fontweight="bold", pad=18)
    ax.text(0, 1.015, spec["subtitle"], transform=ax.transAxes, ha="left", va="bottom", fontsize=9, color="#444444")
    ax.set_xlabel("Calendar year")
    ax.set_ylabel(spec["ylabel"])
    ax.set_xticks(data["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", color="#dddddd", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    if spec["format"] == "percent":
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda val, _: f"{val:.1%}"))
        ax.set_ylim(bottom=0)
    else:
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda val, _: f"{val:,.0f}"))
        ax.set_ylim(bottom=0)
    fig.tight_layout()
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    export = data.copy()
    export["year"] = export["year"].astype(int)
    export.to_csv(OUT / f"values_{option_id}.csv", index=False, float_format="%.8f")

print(data.to_string(index=False, formatters={
    "share_all_crashes": "{:.4%}".format,
    "share_usable_factor_crashes": "{:.4%}".format,
}))
