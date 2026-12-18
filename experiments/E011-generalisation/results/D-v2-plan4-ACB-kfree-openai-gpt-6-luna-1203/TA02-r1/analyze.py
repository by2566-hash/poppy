from datetime import date, timedelta
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
PARQUET = ROOT / "data" / "crashes.parquet"
START = date(2013, 1, 1)
END = date(2025, 12, 31)


def fetch(columns):
    selected = ", ".join(f'"{column}"' for column in columns)
    return duckdb.connect().execute(
        f"SELECT {selected} FROM read_parquet(?) WHERE crash_date BETWEEN ? AND ?",
        [str(PARQUET), START, END],
    ).fetchdf()


def day_group(dt):
    return "Weekend" if dt.weekday() >= 5 else "Weekday"


def save_option(option_id, frame, outcome_columns, metric_label, title, subtitle, denominator_kind):
    frame["crash_date"] = pd.to_datetime(frame["crash_date"]).dt.date
    frame = frame.dropna(subset=outcome_columns).copy()
    frame["day_group"] = frame["crash_date"].map(day_group)
    injury_fatal = pd.Series(False, index=frame.index)
    for column in outcome_columns:
        injury_fatal |= frame[column].gt(0)
    frame["qualifying_crash"] = injury_fatal

    groups = ["Weekday", "Weekend"]
    if denominator_kind == "calendar_days":
        dates = []
        current = START
        while current <= END:
            dates.append(current)
            current += timedelta(days=1)
        day_counts = pd.Series([day_group(dt) for dt in dates]).value_counts()
        denominators = {group: int(day_counts[group]) for group in groups}
        counts = frame.groupby("day_group")["qualifying_crash"].sum()
    else:
        denominators = frame.groupby("day_group").size().astype(int).to_dict()
        counts = frame.groupby("day_group")["qualifying_crash"].sum()

    records = []
    for group in groups:
        denominator = denominators[group]
        numerator = int(counts.get(group, 0))
        metric = numerator / denominator
        records.append(
            {
                "day_group": group,
                "qualifying_crashes": numerator,
                "denominator": denominator,
                "denominator_unit": "calendar days" if denominator_kind == "calendar_days" else "eligible crash rows",
                "metric_value": metric,
                "metric_label": metric_label,
            }
        )
    values = pd.DataFrame(records)
    values.to_csv(OUT / f"values_{option_id}.csv", index=False)

    fig, ax = plt.subplots(figsize=(8, 5.3))
    colors = ["#527A9B", "#D9844B"]
    bars = ax.bar(values["day_group"], values["metric_value"], color=colors, width=0.58)
    ax.set_ylabel(metric_label)
    ax.set_xlabel("Crash date classification")
    ax.set_title(title, fontsize=13, weight="bold", pad=24)
    fig.text(0.5, 0.91, subtitle, ha="center", va="top", fontsize=9, color="#444444")
    ax.grid(axis="y", alpha=0.23)
    ax.set_axisbelow(True)
    if denominator_kind == "crash_rows":
        ax.yaxis.set_major_formatter(plt.matplotlib.ticker.PercentFormatter(1.0))
        labels = [f"{value:.1%}" for value in values["metric_value"]]
    else:
        labels = [f"{value:.2f}" for value in values["metric_value"]]
    ax.bar_label(bars, labels=labels, padding=4, fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


injury_frame = fetch(["crash_date", "number_of_persons_injured", "number_of_persons_killed"])
save_option(
    1,
    injury_frame.copy(),
    ["number_of_persons_injured", "number_of_persons_killed"],
    "Injury-or-fatal crashes per calendar day",
    "Injury-or-fatal crashes per day | NYC police-reported crashes, 2013–2025",
    "Any injury or death is a broad proxy; does not adjust for trips or traffic exposure.",
    "calendar_days",
)
save_option(
    2,
    injury_frame.copy(),
    ["number_of_persons_injured", "number_of_persons_killed"],
    "Share of eligible crash rows involving injury or death",
    "Share of crashes involving injury or death | NYC police-reported crashes, 2013–2025",
    "Conditional on reported crashes; injury severity and trips/traffic exposure are unavailable.",
    "crash_rows",
)

fatal_frame = fetch(["crash_date", "number_of_persons_killed"])
save_option(
    3,
    fatal_frame,
    ["number_of_persons_killed"],
    "Fatal crashes per calendar day",
    "Fatal crashes per day | NYC police-reported crashes, 2013–2025",
    "Fatality is a narrow outcome; does not adjust for trips or traffic exposure.",
    "calendar_days",
)
