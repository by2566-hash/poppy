import re
import textwrap
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
SUV_RE = re.compile(r"SUV|SPORT\s*UTILITY", re.I)
CAR_RE = re.compile(r"PASSENGER\s*(VEHICLE|CAR)|^PASSENGER$|SEDAN|(?:^|\b)(?:2|4)\s*(?:DR|DOOR)(?:\b|$)|^CAR$", re.I)
UNKNOWN = {"", "UNKNOWN", "UNKN", "UNSPECIFIED", "NOT REPORTED", "N/A", "NA", "NULL", "NONE"}


def missing_type(value):
    if value is None or pd.isna(value):
        return True
    return str(value).strip().upper() in UNKNOWN


def is_suv(value):
    return not missing_type(value) and bool(SUV_RE.search(str(value).strip()))


def is_car(value):
    return not missing_type(value) and bool(CAR_RE.search(str(value).strip()))


def add_plot(plan_id, data, event_label, title_metric, subtitle):
    value_column = "event_share_percent"
    x = range(len(data))
    fig, ax = plt.subplots(figsize=(11, 6.4))
    bars = ax.bar(x, data[value_column], color=["#2c7fb8", "#f28e2b"], width=0.62)
    ax.set_xticks(list(x), data["group_label"])
    ax.set_ylabel(f"{event_label} (% of eligible crash rows)")
    ax.set_ylim(0, max(data[value_column].max() * 1.25, 0.2))
    fig.suptitle(title_metric, x=0.10, y=0.97, ha="left", fontsize=15, weight="bold")
    fig.text(0.10, 0.87, textwrap.fill(subtitle, width=135), fontsize=9, color="#444444", va="top")
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)
    for bar, row in zip(bars, data.to_dict("records")):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{row[value_column]:.2f}%\n({row['event_crashes']:,} / {row['eligible_crashes']:,})",
            ha="center",
            va="bottom",
            fontsize=9,
        )
    fig.text(0.10, 0.025, "Crash groups overlap when both classes appear; this is not exposure-based vehicle risk.", fontsize=8, color="#555555")
    fig.subplots_adjust(left=0.10, right=0.98, bottom=0.17, top=0.75)
    fig.savefig(OUT / f"option_{plan_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


con = duckdb.connect()
for plan_id in (1, 2):
    if plan_id == 1:
        outcomes = ["number_of_persons_injured", "number_of_persons_killed"]
        event_label = "Injury-or-fatal crashes"
        title_metric = "NYC share of class-involved crashes with injury or death (2012–2026)\nSUV/sport-utility/station-wagon-coded vs passenger-car-coded crashes"
        subtitle = "All available dates pooled (2012-07-01 through 2026-06-11). SUV-coded labels combine sport utility vehicles and station wagons; outcome-missing rows excluded."
    else:
        outcomes = ["number_of_persons_killed"]
        event_label = "Fatal crashes"
        title_metric = "NYC share of class-involved crashes that are fatal (2012–2026)\nSUV/sport-utility/station-wagon-coded vs passenger-car-coded crashes"
        subtitle = "All available dates pooled (2012-07-01 through 2026-06-11). SUV-coded labels combine sport utility vehicles and station wagons; outcome-missing rows excluded."
    columns = ", ".join(VEHICLE_COLUMNS + outcomes)
    df = con.execute(f"SELECT {columns} FROM read_parquet(?)", [str(DATA)]).df()
    vehicle_types = df[VEHICLE_COLUMNS].apply(lambda col: col.astype("string").str.strip())
    df["suv_group"] = vehicle_types.apply(lambda col: col.map(is_suv)).any(axis=1)
    df["car_group"] = vehicle_types.apply(lambda col: col.map(is_car)).any(axis=1)
    if plan_id == 1:
        complete = df[outcomes].notna().all(axis=1)
        df["event"] = df[outcomes[0]].gt(0) | df[outcomes[1]].gt(0)
    else:
        complete = df[outcomes[0]].notna()
        df["event"] = df[outcomes[0]].gt(0)

    results = []
    for group_key, label in [("suv_group", "SUV / sport-utility / station-wagon-coded"), ("car_group", "Regular passenger-car-coded")]:
        selected = df[group_key] & complete
        eligible = int(selected.sum())
        events = int((selected & df["event"]).sum())
        results.append({
            "group": group_key,
            "group_label": label,
            "eligible_crashes": eligible,
            "event_crashes": events,
            "event_share_percent": 100 * events / eligible,
        })
    results_df = pd.DataFrame(results)
    results_df.to_csv(OUT / f"values_{plan_id}.csv", index=False)
    if plan_id == 1:
        metric = "at least one reported person injured or killed"
    else:
        metric = "at least one reported person killed"
    add_plot(
        plan_id,
        results_df,
        event_label,
        title_metric,
        subtitle + f" Metric: share with {metric}; denominator excludes missing outcome rows.",
    )
