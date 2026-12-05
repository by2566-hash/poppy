from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
UNKNOWN = {"", "unknown", "unk", "unspecified", "n/a", "na", "null", "none", "not known"}
DEFAULTS = {"0", "00000", "99999"}
YEARS = (2013, 2025)
TOP_N = 15


def normalized_zip(value):
    if pd.isna(value):
        return None
    text = str(value).strip()
    if text.endswith(".0") and text[:-2].isdigit():
        text = text[:-2]
    return text


def usable_zip(value):
    text = normalized_zip(value)
    if text is None or text.lower() in UNKNOWN or text in DEFAULTS:
        return False
    return len(text) == 5 and text.isdigit() and 10000 <= int(text) <= 11699


options = [
    (1, None, "Police-reported crash records", "Police-reported motor-vehicle crash records by NYC ZIP, 2013-2025"),
    (2, "number_of_persons_injured", "Reported persons injured", "Reported persons injured in police-reported NYC crashes by ZIP, 2013-2025"),
    (3, "number_of_persons_killed", "Reported persons killed", "Reported persons killed in police-reported NYC crashes by ZIP, 2013-2025"),
]

for option_id, outcome_column, measure_label, title in options:
    selected_columns = ["crash_date", "zip_code"]
    if outcome_column:
        selected_columns.append(outcome_column)
    sql = f"SELECT {', '.join(selected_columns)} FROM read_parquet(?)"
    frame = duckdb.connect().execute(sql, [str(DATA)]).df()
    frame["crash_date"] = pd.to_datetime(frame["crash_date"], errors="coerce")
    frame = frame[frame["crash_date"].dt.year.between(*YEARS)].copy()
    frame["zip_code"] = frame["zip_code"].map(normalized_zip)
    frame = frame[frame["zip_code"].map(usable_zip)].copy()

    if outcome_column:
        # pandas sum skips only missing outcomes; it does not impute them as zero.
        values = frame.groupby("zip_code", as_index=False)[outcome_column].sum(min_count=1)
        values = values.rename(columns={outcome_column: "value"})
    else:
        values = frame.groupby("zip_code", as_index=False).size().rename(columns={"size": "value"})

    values = values.sort_values(["value", "zip_code"], ascending=[False, True]).reset_index(drop=True)
    values.insert(0, "rank", range(1, len(values) + 1))
    values["plotted_in_chart"] = values["rank"] <= TOP_N
    values["value"] = values["value"].astype("int64")
    values.to_csv(OUT / f"values_{option_id}.csv", index=False)

    plotted = values[values["plotted_in_chart"]].sort_values("rank", ascending=False)
    fig, ax = plt.subplots(figsize=(10, 8))
    bars = ax.barh(plotted["zip_code"], plotted["value"], color="#176B87")
    ax.bar_label(bars, labels=[f"{int(value):,}" for value in plotted["value"]], padding=4, fontsize=8)
    ax.set_xlabel(measure_label)
    ax.set_ylabel("ZIP code")
    fig.suptitle(
        title,
        fontsize=14,
        y=0.98,
    )
    fig.text(
        0.10,
        0.935,
        "Top 15 ZIPs; excludes partial 2012/2026 and 30.95% with unusable ZIP; absolute totals, not adjusted for population or traffic exposure.",
        fontsize=8,
        va="top",
    )
    ax.grid(axis="x", alpha=0.2)
    ax.set_axisbelow(True)
    fig.tight_layout(rect=(0, 0, 1, 0.91))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"option_{option_id}: top ZIP {values.iloc[0]['zip_code']} = {int(values.iloc[0]['value']):,}")
