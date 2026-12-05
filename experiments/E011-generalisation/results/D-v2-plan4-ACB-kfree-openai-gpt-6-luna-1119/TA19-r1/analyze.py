import csv
import re
from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
UNKNOWN_TERMS = {"unknown", "unspecified", "not specified", "not reported", "not known", "n/a", "na"}


def factor_label(value):
    if pd.isna(value):
        return "Unknown / unspecified / invalid"
    cleaned = str(value).strip()
    if not cleaned or cleaned.lower() in UNKNOWN_TERMS or re.fullmatch(r"\d+", cleaned):
        return "Unknown / unspecified / invalid"
    return cleaned


def load(columns):
    projection = ", ".join(f'"{column}"' for column in columns)
    return duckdb.sql(
        f"SELECT {projection} FROM read_parquet(?)", params=[str(PARQUET)]
    ).df()


def save_values(option_id, frame):
    frame.to_csv(OUT / f"values_{option_id}.csv", index=False, float_format="%.8f")


def bar_chart(option_id, frame, count_col, title, population, subtitle, x_label):
    plot = frame.sort_values(count_col, ascending=True).reset_index(drop=True)
    height = max(7.0, len(plot) * 0.34 + 2.5)
    fig, ax = plt.subplots(figsize=(13, height))
    y = np.arange(len(plot))
    bars = ax.barh(y, plot[count_col], color="#3478a8")
    ax.set_yticks(y, plot["factor"], fontsize=9)
    ax.set_xlabel(x_label)
    ax.set_title(f"{title}\n{population}", loc="left", fontsize=14, weight="bold", pad=28)
    fig.text(0.125, 0.965, subtitle, ha="left", va="top", fontsize=9, color="#444444")
    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)
    ax.bar_label(bars, labels=[f"{int(value):,}" for value in plot[count_col]], padding=4, fontsize=8)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def aggregate_outcomes(option_id, outcome_cols, title, x_label):
    df = load(["contributing_factor_vehicle_1", *outcome_cols])
    df["factor"] = df["contributing_factor_vehicle_1"].map(factor_label)
    df["metric_count"] = df[outcome_cols].sum(axis=1)
    grouped = df.groupby("factor", as_index=False)["metric_count"].sum()
    grouped = grouped.loc[grouped["metric_count"] > 0].copy()
    denominator = int(grouped["metric_count"].sum())
    grouped["denominator"] = denominator
    grouped["share_pct"] = grouped["metric_count"] / denominator * 100
    grouped = grouped.sort_values("metric_count", ascending=False).reset_index(drop=True)
    save_values(option_id, grouped)
    subtitle = (
        "The primary reported crash factor is an association, not proof of cause; pedestrian exposure is unavailable. "
        "2012 and 2026 are partial years."
    )
    bar_chart(
        option_id,
        grouped,
        "metric_count",
        title,
        "Population: all NYC police-reported crash rows, 2012-2026",
        subtitle,
        x_label,
    )
    return grouped


def annual_share_chart():
    df = load(
        [
            "crash_date",
            "number_of_pedestrians_injured",
            "number_of_pedestrians_killed",
            "contributing_factor_vehicle_1",
        ]
    )
    df["crash_date"] = pd.to_datetime(df["crash_date"], errors="coerce")
    df["year"] = df["crash_date"].dt.year
    df = df.loc[df["year"].between(2013, 2025)].copy()
    valid_outcomes = df["number_of_pedestrians_injured"].notna() & df[
        "number_of_pedestrians_killed"
    ].notna()
    harmed = valid_outcomes & (
        (df["number_of_pedestrians_injured"] > 0)
        | (df["number_of_pedestrians_killed"] > 0)
    )
    df = df.loc[harmed].copy()
    df["factor"] = df["contributing_factor_vehicle_1"].map(factor_label)
    counts = df.groupby(["year", "factor"]).size().rename("crash_count").reset_index()
    denominators = df.groupby("year").size().rename("annual_denominator")
    counts["annual_denominator"] = counts["year"].map(denominators)
    counts["share_pct"] = counts["crash_count"] / counts["annual_denominator"] * 100

    years = list(range(2013, 2026))
    factors = sorted(counts["factor"].unique())
    complete = pd.MultiIndex.from_product([years, factors], names=["year", "factor"]).to_frame(index=False)
    values = complete.merge(counts, on=["year", "factor"], how="left")
    values["crash_count"] = values["crash_count"].fillna(0).astype(int)
    values["annual_denominator"] = values["year"].map(denominators).astype(int)
    values["share_pct"] = values["crash_count"] / values["annual_denominator"] * 100
    order = (
        values.groupby("factor")["crash_count"]
        .sum()
        .sort_values(ascending=False)
        .index.tolist()
    )
    values["factor"] = pd.Categorical(values["factor"], categories=order, ordered=True)
    values = values.sort_values(["factor", "year"]).reset_index(drop=True)
    save_values(3, values)

    pivot = values.pivot(index="factor", columns="year", values="share_pct").loc[order, years]
    fig_height = max(8.0, len(order) * 0.36 + 2.8)
    fig, ax = plt.subplots(figsize=(14, fig_height))
    image = ax.imshow(pivot.to_numpy(), aspect="auto", interpolation="nearest", cmap="YlOrRd")
    ax.set_xticks(np.arange(len(years)), years)
    ax.set_yticks(np.arange(len(order)), order, fontsize=8)
    ax.set_xlabel("Complete calendar year")
    ax.set_title(
        "Annual share of pedestrian-harm crash events by primary reported factor\n"
        "Population: NYC crashes with a recorded pedestrian injury or death, complete years 2013-2025",
        loc="left",
        fontsize=14,
        weight="bold",
        pad=30,
    )
    fig.text(
        0.125,
        0.965,
        "Shares use each year's pedestrian-harm crash rows; not exposure-based danger or proof of causation. "
        "Unknown/unspecified/invalid factors are retained; 2012 and 2026 partial years are excluded.",
        ha="left",
        va="top",
        fontsize=9,
        color="#444444",
    )
    colorbar = fig.colorbar(image, ax=ax, pad=0.02)
    colorbar.set_label("Share of that year's pedestrian-harm crashes (%)")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(OUT / "option_3.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    return values


def main():
    aggregate_outcomes(
        1,
        ["number_of_pedestrians_injured", "number_of_pedestrians_killed"],
        "Recorded pedestrian injuries + deaths by primary reported vehicle factor",
        "Recorded pedestrian injuries and deaths (people)",
    )
    aggregate_outcomes(
        2,
        ["number_of_pedestrians_killed"],
        "Recorded pedestrian deaths by primary reported vehicle factor",
        "Recorded pedestrian deaths (people)",
    )
    annual_share_chart()


if __name__ == "__main__":
    main()
