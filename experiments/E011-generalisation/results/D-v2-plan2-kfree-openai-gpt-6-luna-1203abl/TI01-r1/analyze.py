from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
CAR_LABELS = {
    "PASSENGER VEHICLE",
    "SEDAN",
    "2 DR SEDAN",
    "4 DR SEDAN",
    "STATION WAGON/SPORT UTILITY VEHICLE",
    "SPORT UTILITY / STATION WAGON",
}
GROUP_LABELS = {
    "Taxi-coded only": "Taxi-coded only",
    "Passenger-car-coded only": "Passenger-car proxy-coded only",
}


def normalize(value):
    if pd.isna(value):
        return ""
    return " ".join(str(value).strip().upper().split())


def classify(row):
    labels = {normalize(row[col]) for col in TYPE_COLS}
    labels.discard("")
    taxi = any("TAXI" in label for label in labels)
    car = any(label in CAR_LABELS for label in labels)
    if taxi and car:
        return "overlap"
    if taxi:
        return "Taxi-coded only"
    if car:
        return "Passenger-car-coded only"
    return "unclassified"


def save_chart(path, title, subtitle, metric_label, values):
    groups = list(values["group"])
    y = list(range(len(groups)))
    vals = list(values["value"])
    fig, ax = plt.subplots(figsize=(10, 5.6))
    colors = ["#3572A5", "#D47A37"]
    bars = ax.barh(y, vals, color=colors, height=0.58)
    ax.set_yticks(y, groups)
    ax.invert_yaxis()
    ax.set_xlabel(metric_label)
    ax.set_title(title, loc="left", fontsize=15, weight="bold", pad=18)
    ax.text(0, 1.02, subtitle, transform=ax.transAxes, fontsize=9.5, color="#4b5563", va="bottom")
    ax.grid(axis="x", color="#d9dee5", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#aab2bd")
    max_value = max(vals) if vals else 1
    ax.set_xlim(0, max_value * 1.27)
    for bar, value, denom in zip(bars, vals, values["denominator"]):
        ax.text(value + max_value * 0.025, bar.get_y() + bar.get_height() / 2,
                f"{value:.2f}  (n={denom:,})", va="center", fontsize=10)
    fig.subplots_adjust(left=0.27, right=0.98, top=0.79, bottom=0.17)
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    query = """
        SELECT crash_date, vehicle_type_code1, vehicle_type_code2,
               vehicle_type_code3, vehicle_type_code4, vehicle_type_code5,
               number_of_persons_injured, number_of_persons_killed
        FROM read_parquet(?)
        WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    """
    df = duckdb.connect().execute(query, [str(ROOT / "data/crashes.parquet")]).df()
    df["group"] = df.apply(classify, axis=1)
    df = df[df["group"].isin(GROUP_LABELS)].copy()
    df["group"] = df["group"].map(GROUP_LABELS)

    # Framing 1: aggregate reported injured people per 100 crashes with known injury counts.
    injury_rows = df[df.number_of_persons_injured.notna()]
    rows = []
    for group, chunk in injury_rows.groupby("group", sort=False):
        denominator = len(chunk)
        numerator = int(chunk.number_of_persons_injured.sum())
        rows.append({"group": group, "numerator_injured_people": numerator,
                     "denominator_crashes": denominator,
                     "value_injured_people_per_100_crashes": numerator / denominator * 100})
    values1 = pd.DataFrame(rows)
    values1.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")
    chart1 = values1.rename(columns={"value_injured_people_per_100_crashes": "value",
                                   "denominator_crashes": "denominator"})
    save_chart(
        OUT / "option_1.png",
        "Reported injured persons per 100 crashes\nTaxi-coded-only vs passenger-car-proxy-coded-only, NYC, 2013–2025",
        "Crash-level burden, not risk per trip; injuries are not assigned to the coded vehicle.",
        "Reported injured persons per 100 crash records",
        chart1,
    )

    # Framing 2: share of crashes with at least one reported injury or death.
    casualty_rows = df[df.number_of_persons_injured.notna() & df.number_of_persons_killed.notna()]
    casualty_rows = casualty_rows.copy()
    casualty_rows["casualty_crash"] = ((casualty_rows.number_of_persons_injured > 0) |
                                       (casualty_rows.number_of_persons_killed > 0))
    rows = []
    for group, chunk in casualty_rows.groupby("group", sort=False):
        denominator = len(chunk)
        numerator = int(chunk.casualty_crash.sum())
        rows.append({"group": group, "numerator_crashes_with_injury_or_death": numerator,
                     "denominator_crashes": denominator,
                     "value_percent_crashes_with_injury_or_death": numerator / denominator * 100})
    values2 = pd.DataFrame(rows)
    values2.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")
    chart2 = values2.rename(columns={"value_percent_crashes_with_injury_or_death": "value",
                                   "denominator_crashes": "denominator"})
    save_chart(
        OUT / "option_2.png",
        "Crashes with reported injury or death (% of crashes)\nTaxi-coded-only vs passenger-car-proxy-coded-only, NYC, 2013–2025",
        "Crash-level casualty share, not risk per trip; overlapping taxi/car crashes excluded.",
        "Percent of exclusive-class crash records",
        chart2,
    )


if __name__ == "__main__":
    main()
