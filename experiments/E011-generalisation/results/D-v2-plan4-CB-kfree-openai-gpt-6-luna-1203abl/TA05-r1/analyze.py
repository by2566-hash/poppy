from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
PARQUET = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
YEARS = list(range(2016, 2026))
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]


def classify(value):
    text = "" if pd.isna(value) else str(value).strip().upper()
    return "SUV" in text or "SPORT UTILITY" in text, "SEDAN" in text


def build_data(outcome):
    columns = ["crash_date", *VEHICLE_COLUMNS, outcome]
    con = duckdb.connect()
    data = con.execute(
        f"SELECT {', '.join(columns)} FROM read_parquet(?) WHERE crash_date >= DATE '2016-01-01' AND crash_date < DATE '2026-01-01'",
        [str(PARQUET)],
    ).df()
    con.close()
    data["year"] = pd.to_datetime(data["crash_date"]).dt.year

    any_suv = data[VEHICLE_COLUMNS].apply(
        lambda column: column.map(lambda value: classify(value)[0])
    ).any(axis=1)
    any_sedan = data[VEHICLE_COLUMNS].apply(
        lambda column: column.map(lambda value: classify(value)[1])
    ).any(axis=1)
    data["group"] = "outside comparison"
    data.loc[any_suv & ~any_sedan, "group"] = "SUV-only"
    data.loc[any_sedan & ~any_suv, "group"] = "sedan-only"
    data = data.loc[data.group.isin(["SUV-only", "sedan-only"]) & data[outcome].notna()].copy()
    data["outcome_event"] = data[outcome].gt(0)

    grouped = data.groupby(["year", "group"], observed=True).agg(
        outcome_crashes=("outcome_event", "sum"),
        eligible_crashes=("outcome_event", "size"),
    )
    rows = []
    for year in YEARS:
        for group in ["SUV-only", "sedan-only"]:
            if (year, group) in grouped.index:
                numerator = int(grouped.loc[(year, group), "outcome_crashes"])
                denominator = int(grouped.loc[(year, group), "eligible_crashes"])
            else:
                numerator, denominator = 0, 0
            rows.append(
                {
                    "year": year,
                    "group": group,
                    "outcome_crashes": numerator,
                    "eligible_crashes": denominator,
                    "percent": 100 * numerator / denominator if denominator else None,
                }
            )
    return pd.DataFrame(rows)


def make_chart(option_id, values, title, ylabel, footnote):
    colors = {"SUV-only": "#c44e52", "sedan-only": "#4c72b0"}
    fig, ax = plt.subplots(figsize=(10.5, 6.2))
    for group in ["SUV-only", "sedan-only"]:
        subset = values.loc[values.group.eq(group)]
        ax.plot(
            subset.year,
            subset.percent,
            marker="o",
            linewidth=2.4,
            markersize=5,
            color=colors[group],
            label=group,
        )
    ax.set_title(title, fontsize=14, weight="bold", loc="left", pad=14)
    ax.set_ylabel(ylabel)
    ax.set_xlabel("Crash year")
    ax.set_xticks(YEARS)
    ax.tick_params(axis="x", rotation=35)
    ax.grid(axis="y", color="#d9d9d9", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, ncol=2, loc="upper left")
    fig.text(0.01, 0.01, footnote, ha="left", fontsize=9, color="#555555")
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    options = [
        (
            1,
            "number_of_persons_injured",
            "Annual share of NYC SUV-only vs sedan-only crashes with ≥1 person injured (2016–2025)",
            "Crashes with ≥1 person injured (%)",
            "Crash-level injury outcome; no vehicle-specific risk or driving exposure. Sedan labels proxy regular cars; only clear SUV/sport-utility or sedan labels are included.",
        ),
        (
            2,
            "number_of_persons_killed",
            "Annual share of NYC SUV-only vs sedan-only crashes with ≥1 person killed (2016–2025)",
            "Crashes with ≥1 person killed (%)",
            "Crash-level fatality outcome; no vehicle-specific risk or driving exposure. Sedan labels proxy regular cars; only clear SUV/sport-utility or sedan labels are included.",
        ),
    ]
    for option_id, outcome, title, ylabel, footnote in options:
        values = build_data(outcome)
        values.to_csv(OUT / f"values_{option_id}.csv", index=False, float_format="%.6f")
        make_chart(option_id, values, title, ylabel, footnote)


if __name__ == "__main__":
    main()
