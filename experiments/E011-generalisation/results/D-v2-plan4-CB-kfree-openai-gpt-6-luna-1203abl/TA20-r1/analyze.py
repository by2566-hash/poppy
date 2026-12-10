from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
PARQUET = str(ROOT / "data" / "crashes.parquet")
START_YEAR = 2013
END_YEAR = 2025
TOP_N = 15

OPTIONS = [
    {
        "id": 1,
        "outcome": None,
        "metric": "Police-reported crash count",
        "title": "Manhattan streets with the most reported crashes",
        "subtitle": "2013–2025 · 69,575 of 322,466 Manhattan crashes (21.6%) lacked a usable street name · Not exposure-adjusted",
        "ylabel": "Police-reported crashes",
        "missing_outcome_note": "",
    },
    {
        "id": 2,
        "outcome": "number_of_persons_injured",
        "metric": "Reported persons injured (sum)",
        "title": "Manhattan streets with the most reported crash injuries",
        "subtitle": "2013–2025 · 21.6% lacked a usable street name; 2 eligible injury counts missing · Not exposure-adjusted",
        "ylabel": "Reported persons injured",
        "missing_outcome_note": "",
    },
    {
        "id": 3,
        "outcome": "number_of_persons_killed",
        "metric": "Reported persons killed (sum)",
        "title": "Manhattan streets with the most reported crash deaths",
        "subtitle": "2013–2025 · 21.6% lacked a usable street name; 1 eligible death count missing · Not exposure-adjusted",
        "ylabel": "Reported persons killed",
        "missing_outcome_note": "",
    },
]

con = duckdb.connect()
for option in OPTIONS:
    outcome = option["outcome"]
    if outcome is None:
        metric_sql = "COUNT(*)"
        filter_sql = ""
    else:
        metric_sql = f"SUM({outcome})"
        filter_sql = f"AND {outcome} IS NOT NULL"

    result = con.execute(
        f"""
        SELECT TRIM(on_street_name) AS street, {metric_sql} AS value
        FROM read_parquet('{PARQUET}')
        WHERE YEAR(crash_date) BETWEEN {START_YEAR} AND {END_YEAR}
          AND UPPER(TRIM(borough)) = 'MANHATTAN'
          AND on_street_name IS NOT NULL AND TRIM(on_street_name) <> ''
          AND UPPER(TRIM(on_street_name)) NOT IN ('UNKNOWN', 'UNKN', 'N/A', 'NA', 'NOT REPORTED', 'UNSPECIFIED', 'NONE', 'NULL', '0')
          {filter_sql}
        GROUP BY street
        """
    ).df()
    result["value"] = result["value"].astype("int64")
    result = result.sort_values(["value", "street"], ascending=[False, True]).reset_index(drop=True)
    cutoff = result.loc[min(TOP_N, len(result)) - 1, "value"]
    result = result[result["value"] >= cutoff].copy().reset_index(drop=True)
    result.insert(0, "rank", result["value"].rank(method="min", ascending=False).astype("int64"))
    result.to_csv(OUT / f"values_{option['id']}.csv", index=False)

    plot_data = result.sort_values("value", ascending=True)
    height = max(6.5, 0.42 * len(plot_data) + 2.1)
    fig, ax = plt.subplots(figsize=(12, height))
    bars = ax.barh(plot_data["street"], plot_data["value"], color="#146B78", height=0.72)
    ax.bar_label(bars, labels=[f"{int(v):,}" for v in plot_data["value"]], padding=5, fontsize=9)
    ax.set_title(option["title"], loc="left", fontsize=18, fontweight="bold", pad=23)
    ax.text(0, 1.015, option["subtitle"], transform=ax.transAxes, ha="left", va="bottom", fontsize=9.5, color="#4B5563")
    ax.set_xlabel(option["ylabel"], fontsize=10)
    ax.set_ylabel("")
    ax.grid(axis="x", color="#D7DEE3", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#AAB4BC")
    ax.tick_params(axis="y", labelsize=9, length=0, pad=8)
    ax.tick_params(axis="x", labelsize=9, colors="#4B5563")
    ax.set_xlim(0, max(plot_data["value"]) * 1.18)
    fig.text(0.01, 0.012, "Source: NYC police-reported motor vehicle crash records. Street names use the recorded on-street field; ranks are cumulative over the stated years.", fontsize=8, color="#58636B")
    fig.tight_layout(rect=(0, 0.035, 1, 0.98))
    fig.savefig(OUT / f"option_{option['id']}.png", dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)

con.close()
