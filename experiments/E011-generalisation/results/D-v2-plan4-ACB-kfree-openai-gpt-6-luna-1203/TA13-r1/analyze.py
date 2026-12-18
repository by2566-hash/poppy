import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"


def zip_label(value):
    if value is None:
        return "Unknown/invalid"
    text = str(value).strip().upper()
    if not text or text in {"UNKNOWN", "UNK", "N/A", "NA", "NULL", "NONE", "MISSING"}:
        return "Unknown/invalid"
    if text in {"0", "00000", "99999"}:
        return "Unknown/invalid"
    if len(text) != 5 or not text.isdigit() or not 10001 <= int(text) <= 11697:
        return "Unknown/invalid"
    return text


def write_option(option_id, data, value_column, title, subtitle, footnote):
    grouped = data.groupby("zip_label", dropna=False)[value_column].sum().sort_values(ascending=False)
    unknown_value = int(grouped.get("Unknown/invalid", 0))
    valid = grouped.drop(labels=["Unknown/invalid"], errors="ignore").sort_values(ascending=False).head(10)
    values = [(str(zip_code), int(value), "ZIP code", rank) for rank, (zip_code, value) in enumerate(valid.items(), 1)]
    values.append(("Unknown/invalid", unknown_value, "unlocated group", ""))
    values_path = OUT / f"values_{option_id}.csv"
    with values_path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["group", "metric_value", "group_type", "rank_among_valid_zip_codes"])
        writer.writerows(values)

    fig, (ax, unknown_ax) = plt.subplots(
        1, 2, figsize=(12, 6), gridspec_kw={"width_ratios": [4.5, 1.5]}
    )
    plot_valid = valid.sort_values(ascending=True)
    bars = ax.barh(plot_valid.index.astype(str), plot_valid.values, color="#2878A5")
    ax.set_xlabel("Count")
    ax.set_ylabel("Recorded ZIP code")
    ax.set_title("Top 10 valid ZIP codes")
    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)
    for bar, value in zip(bars, plot_valid.values):
        ax.text(value, bar.get_y() + bar.get_height() / 2, f" {int(value):,}", va="center", fontsize=9)

    unknown_bar = unknown_ax.barh(["Unknown/\ninvalid"], [unknown_value], color="#9B9B9B")
    unknown_ax.set_xlabel("Count (separate scale)")
    unknown_ax.set_ylabel("")
    unknown_ax.set_title("Not a ZIP code")
    unknown_ax.grid(axis="x", alpha=0.25)
    unknown_ax.set_axisbelow(True)
    unknown_ax.tick_params(axis="y", length=0)
    unknown_ax.text(unknown_value, unknown_bar[0].get_y() + unknown_bar[0].get_height() / 2,
                    f" {unknown_value:,}", va="center", fontsize=9)

    fig.suptitle(title, fontsize=14, y=0.98)
    fig.text(0.5, 0.925, subtitle, ha="center", fontsize=9)
    fig.text(0.5, 0.02, footnote, ha="center", fontsize=8)
    fig.tight_layout(rect=[0.03, 0.06, 0.98, 0.89])
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


con = duckdb.connect()
crashes = con.execute(
    """
    SELECT CAST(crash_date AS DATE) AS crash_date,
           CAST(zip_code AS VARCHAR) AS zip_code
    FROM read_parquet(?)
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    """,
    [str(PARQUET)],
).fetchdf()
outcomes = con.execute(
    """
    SELECT CAST(crash_date AS DATE) AS crash_date,
           CAST(zip_code AS VARCHAR) AS zip_code,
           number_of_persons_injured,
           number_of_persons_killed
    FROM read_parquet(?)
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    """,
    [str(PARQUET)],
).fetchdf()
con.close()
crashes["zip_label"] = crashes["zip_code"].map(zip_label)
crashes["crash_rows"] = 1
write_option(
    1,
    crashes,
    "crash_rows",
    "Police-reported crash rows by recorded ZIP (2013–2025)",
    "Complete calendar years; top 10 valid ZIPs plus Unknown/invalid, shown on a separate scale",
    "Raw counts do not adjust for traffic, population, road use, or time at risk; partial 2012 and 2026 are excluded.",
)

outcomes["zip_label"] = outcomes["zip_code"].map(zip_label)
complete_outcomes = outcomes[
    outcomes["number_of_persons_injured"].notna()
    & outcomes["number_of_persons_killed"].notna()
].copy()
complete_outcomes["recorded_people_affected"] = (
    complete_outcomes["number_of_persons_injured"]
    + complete_outcomes["number_of_persons_killed"]
)
write_option(
    2,
    complete_outcomes,
    "recorded_people_affected",
    "Reported persons injured + killed by crash ZIP (2013–2025)",
    "Complete calendar years; both person-outcome fields recorded; top 10 valid ZIPs plus Unknown/invalid on separate scales",
    "Totals are not population-adjusted risk or per-crash severity; 42 rows with either outcome missing are excluded, and partial 2012/2026 are omitted.",
)
