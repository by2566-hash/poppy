import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
YEARS = range(2013, 2026)

df = duckdb.connect().execute(
    "SELECT crash_date, vehicle_type_code1, vehicle_type_code2, vehicle_type_code3, "
    "vehicle_type_code4, vehicle_type_code5, number_of_persons_injured "
    "FROM read_parquet(?) WHERE crash_date >= DATE '2013-01-01' "
    "AND crash_date < DATE '2026-01-01'",
    [str(ROOT / "data" / "crashes.parquet")],
).fetchdf()
df["year"] = df["crash_date"].dt.year

def normalized(series):
    return series.astype("string").str.strip().str.casefold()

membership = {"Taxi": pd.Series(False, index=df.index), "Sedan": pd.Series(False, index=df.index)}
for col in TYPE_COLS:
    codes = normalized(df[col])
    membership["Taxi"] |= codes.eq("taxi").fillna(False)
    membership["Sedan"] |= codes.eq("sedan").fillna(False)

stats = []
for group, mask in membership.items():
    cohort = df.loc[mask & df["number_of_persons_injured"].notna()].copy()
    for year in YEARS:
        year_rows = cohort[cohort["year"] == year]
        if not year_rows.empty:
            injury_crashes = int((year_rows["number_of_persons_injured"] > 0).sum())
            people_injured = int(year_rows["number_of_persons_injured"].sum())
            n_crashes = len(year_rows)
            stats.append(
                {
                    "year": year,
                    "group": group,
                    "crashes_with_reported_injury": injury_crashes,
                    "persons_injured": people_injured,
                    "crash_rows": n_crashes,
                    "injury_crash_share_percent": 100 * injury_crashes / n_crashes,
                    "mean_persons_injured_per_crash": people_injured / n_crashes,
                }
            )

stats_df = pd.DataFrame(stats).sort_values(["group", "year"])

styles = {"Taxi": "o-", "Sedan": "s-"}
colors = {"Taxi": "#0072B2", "Sedan": "#D55E00"}

for plan_id, column, numerator, ylabel, title, limitation, fmt in [
    (
        1,
        "injury_crash_share_percent",
        "crashes_with_reported_injury",
        "Crash rows with ≥1 reported injury (%)",
        "Share of Taxi- and Sedan-coded crash rows with ≥1 reported injury, NYC, 2013–2025",
        "Crash-level outcome, not per-trip risk; exact vehicle codes do not establish taxi trips or private-car use. Groups overlap, and Sedan-coded coverage changes sharply in 2016–2017.",
        "{:.1f}%",
    ),
    (
        2,
        "mean_persons_injured_per_crash",
        "persons_injured",
        "Reported injured persons per crash row",
        "Mean injuries in Taxi- and Sedan-coded crash rows, NYC, 2013–2025",
        "Crash-level injuries are not attributable to the coded vehicle; this is not per-trip risk. Exact vehicle codes are incomplete proxies, groups overlap, and Sedan-coded coverage changes sharply in 2016–2017.",
        "{:.3f}",
    ),
]:
    plotted = stats_df[["year", "group", numerator, "crash_rows", column]].copy()
    plotted = plotted.rename(
        columns={numerator: "numerator", "crash_rows": "denominator", column: "metric_value"}
    )
    plotted.to_csv(OUT / f"values_{plan_id}.csv", index=False, quoting=csv.QUOTE_MINIMAL)

    fig, ax = plt.subplots(figsize=(11.5, 6.3))
    for group in ("Taxi", "Sedan"):
        line = stats_df[stats_df["group"] == group]
        ax.plot(line["year"], line[column], styles[group], color=colors[group],
                linewidth=2, markersize=5, label=f"{group}-coded crashes")
    ax.set_title(title, loc="left", fontsize=14, fontweight="bold", pad=27)
    ax.text(0, 1.015, "Exact normalized code match in any of five vehicle slots; annual values use rows with nonmissing injury totals.",
            transform=ax.transAxes, fontsize=9, color="#444444", va="bottom")
    ax.set_xlabel("Crash year")
    ax.set_ylabel(ylabel)
    if plan_id == 1:
        ax.set_ylim(0, 100)
    else:
        ax.set_ylim(0, 0.8)
    ax.set_xticks(list(YEARS))
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", color="#dddddd", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="best")
    fig.text(0.01, 0.015, limitation, fontsize=8.5, color="#444444", wrap=True)
    fig.tight_layout(rect=(0, 0.06, 1, 0.96))
    fig.savefig(OUT / f"option_{plan_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
