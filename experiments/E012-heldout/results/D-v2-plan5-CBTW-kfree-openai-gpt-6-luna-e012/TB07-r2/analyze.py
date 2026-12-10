from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]


def load_analysis_rows():
    cols = ", ".join(["crash_date", "number_of_persons_injured", *TYPE_COLUMNS])
    con = duckdb.connect()
    df = con.execute(f"SELECT {cols} FROM read_parquet(?)", [str(DATA)]).fetchdf()
    df["crash_date"] = pd.to_datetime(df["crash_date"], errors="coerce")
    df = df[df.crash_date.notna()].copy()
    df["year"] = df.crash_date.dt.year.astype(int)

    emergency = pd.Series(False, index=df.index)
    for column in TYPE_COLUMNS:
        value = df[column].astype("string").str.strip()
        emergency |= value.str.contains(r"AMBULANCE|FIRE\s*TRUCK", case=False, regex=True, na=False)
    df["group"] = emergency.map({True: "Recorded ambulance/fire truck", False: "No matching recorded type"})
    # A missing injury total is unknown, not a zero; exclude it from both measures.
    return df[df.number_of_persons_injured.notna()].copy()


def summarize(df):
    result = (
        df.groupby(["year", "group"], observed=True)
        .agg(
            eligible_crashes=("number_of_persons_injured", "size"),
            crashes_with_injury=("number_of_persons_injured", lambda s: int((s > 0).sum())),
            total_persons_injured=("number_of_persons_injured", "sum"),
        )
        .reset_index()
    )
    result["share_crashes_with_injury"] = result.crashes_with_injury / result.eligible_crashes
    result["mean_persons_injured_per_crash"] = result.total_persons_injured / result.eligible_crashes
    return result


def make_chart(summary, option_id, metric_column, ylabel, title, subtitle):
    colors = {"Recorded ambulance/fire truck": "#c44e52", "No matching recorded type": "#4c72b0"}
    fig, ax = plt.subplots(figsize=(11.5, 6.4))
    for label in ["Recorded ambulance/fire truck", "No matching recorded type"]:
        part = summary[summary.group == label].sort_values("year")
        ax.plot(part.year, part[metric_column], marker="o", linewidth=2, markersize=4.5, label=label, color=colors[label])
    ax.set_title(title, loc="left", fontsize=14, weight="bold", pad=34)
    ax.text(0, 1.015, subtitle, transform=ax.transAxes, fontsize=9, color="#444444", va="bottom")
    ax.set_xlabel("Crash year (2012 and 2026 are partial years)")
    ax.set_ylabel(ylabel)
    ax.set_xticks(sorted(summary.year.unique()))
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False, loc="best")
    fig.tight_layout()
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    summary = summarize(load_analysis_rows())
    summary.to_csv(OUT / "values_1.csv", index=False)
    summary.to_csv(OUT / "values_2.csv", index=False)
    make_chart(
        summary,
        1,
        "share_crashes_with_injury",
        "Share of crashes with at least one person injured",
        "Share of NYC police-reported crashes with an injury, by recorded vehicle type",
        "Injury means number_of_persons_injured > 0; 18 crashes with missing totals excluded. Vehicle type does not show response status or causation.",
    )
    make_chart(
        summary,
        2,
        "mean_persons_injured_per_crash",
        "Mean persons injured per crash",
        "Mean injured persons per NYC police-reported crash, by recorded vehicle type",
        "Mean uses nonmissing number_of_persons_injured; 18 crashes with missing totals excluded. Vehicle type does not show response status or causation.",
    )


if __name__ == "__main__":
    main()
