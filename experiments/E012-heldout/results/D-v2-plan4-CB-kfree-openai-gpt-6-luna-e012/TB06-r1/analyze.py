import json
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
YEARS = list(range(2013, 2026))
VALID_BOROUGHS = {"BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND"}


def load_population(group_column: str) -> pd.DataFrame:
    con = duckdb.connect()
    frame = con.execute(
        f'SELECT crash_date, "{group_column}" AS raw_group FROM read_parquet(?) '
        "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'",
        [str(DATA)],
    ).df()
    con.close()
    frame["year"] = pd.to_datetime(frame["crash_date"]).dt.year.astype(int)
    raw = frame["raw_group"].astype("string").str.strip()
    upper = raw.str.upper()
    unknown = raw.isna() | raw.eq("") | upper.isin(
        {"UNKNOWN", "UNKN", "N/A", "NA", "NONE", "NULL", "NOT RECORDED"}
    )
    if group_column == "borough":
        frame["group"] = np.where(upper.isin(VALID_BOROUGHS), upper, "Unknown/nonstandard")
        frame["canonical"] = frame["group"].ne("Unknown/nonstandard")
    else:
        canonical = raw.str.fullmatch(r"[0-9]{5}", na=False) & ~upper.isin({"00000", "10000", "99999"})
        frame["group"] = np.where(canonical, raw, "Unknown/nonstandard")
        frame["canonical"] = canonical
    return frame[["year", "group", "canonical"]]


def calculate_series(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    observed = frame.groupby(["year", "group"]).size().rename("crash_count").reset_index()
    groups = sorted(observed["group"].unique())
    grid = pd.MultiIndex.from_product([YEARS, groups], names=["year", "group"]).to_frame(index=False)
    values = grid.merge(observed, on=["year", "group"], how="left")
    values["crash_count"] = values["crash_count"].fillna(0).astype(int)
    x = np.asarray(YEARS, dtype=float)
    slopes = {}
    intercepts = {}
    for group, rows in values.groupby("group"):
        y = rows.sort_values("year")["crash_count"].to_numpy(dtype=float)
        fit = np.polyfit(x, y, 1)
        slopes[group] = float(fit[0])
        intercepts[group] = float(fit[1])
    values["trend_slope_crashes_per_year"] = values["group"].map(slopes)
    values["fitted_trend_count"] = values.apply(
        lambda row: slopes[row["group"]] * row["year"] + intercepts[row["group"]], axis=1
    )
    return values, pd.DataFrame(
        [{"group": group, "trend_slope_crashes_per_year": slope} for group, slope in slopes.items()]
    )


def plot_option(option_id: int, group_column: str, frame: pd.DataFrame) -> None:
    plan = json.loads((OUT / f"plan_{option_id}.json").read_text())
    values, rankings = calculate_series(frame)
    if group_column == "borough":
        display_groups = sorted(values["group"].unique(), key=lambda group: -float(rankings.loc[rankings.group == group, "trend_slope_crashes_per_year"].iloc[0]))
        title = "Annual police-reported crash counts by NYC borough, 2013–2025"
        subtitle = "Population: all reported crash records; labels show fitted linear trend slope (crashes/year)."
    else:
        canonical_groups = frame.loc[frame["canonical"], "group"].drop_duplicates().tolist()
        ranked = rankings[rankings["group"].isin(canonical_groups)].sort_values(
            ["trend_slope_crashes_per_year", "group"], ascending=[False, True]
        )
        top = ranked.head(10)["group"].tolist()
        plotted = values[values["group"].isin(top)].pivot(index="group", columns="year", values="crash_count")
        zip_values = ranked[ranked["group"].isin(top)][["group", "trend_slope_crashes_per_year"]].copy()
        zip_values["crash_count_2013"] = zip_values["group"].map(plotted[2013])
        zip_values["crash_count_2025"] = zip_values["group"].map(plotted[2025])
        zip_values = zip_values.sort_values("trend_slope_crashes_per_year", ascending=False)
        zip_values.to_csv(OUT / f"values_{option_id}.csv", index=False)
        fig, ax = plt.subplots(figsize=(10.5, 6.2))
        display = zip_values.sort_values("trend_slope_crashes_per_year", ascending=True)
        bars = ax.barh(display["group"], display["trend_slope_crashes_per_year"], color="#3b82a0")
        for bar, slope in zip(bars, display["trend_slope_crashes_per_year"]):
            ax.text(bar.get_width() + 0.025, bar.get_y() + bar.get_height() / 2,
                    f"{slope:+.2f}", va="center", fontsize=9)
        ax.invert_yaxis()
        ax.set_title("Fastest fitted trends in NYC ZIP-code crash counts, 2013–2025",
                     loc="left", fontsize=14, weight="bold", pad=26)
        ax.text(0, 1.01,
                "Population: reported crashes assigned to canonical five-digit ZIPs; slope is crashes/year.",
                transform=ax.transAxes, fontsize=9, va="bottom")
        ax.set_xlabel("OLS trend slope in annual crash count (crashes/year)")
        ax.set_ylabel("ZIP code")
        ax.grid(axis="x", alpha=0.25)
        ax.set_xlim(left=0)
        footnote = ("2012 and 2026 partial years excluded. 30.99% of included records are missing, noncanonical, "
                    "or default-like (including 10000); retained as Unknown/nonstandard, not ranked. Counts are "
                    "not exposure-adjusted; total rows fell by 98,568 from 2019 to 2020.")
        fig.subplots_adjust(left=0.12, right=0.96, top=0.85, bottom=0.22)
        fig.text(0.12, 0.04, footnote, fontsize=8, va="bottom", wrap=True)
        fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
        plt.close(fig)
        return

    shown = values[values["group"].isin(display_groups)].copy().sort_values(["group", "year"])
    shown.to_csv(OUT / f"values_{option_id}.csv", index=False)
    fig, ax = plt.subplots(figsize=(11, 7.2))
    palette = plt.get_cmap("tab10")
    for index, group in enumerate(display_groups):
        rows = shown[shown["group"] == group].sort_values("year")
        slope = float(rows["trend_slope_crashes_per_year"].iloc[0])
        color = "#777777" if group == "Unknown/nonstandard" else palette(index % 10)
        ax.plot(rows["year"], rows["crash_count"], marker="o", linewidth=1.7, color=color,
                label=f"{group} ({slope:+.1f}/yr)")
        ax.plot(rows["year"], rows["fitted_trend_count"], linestyle="--", linewidth=1.1,
                color=color, alpha=0.75)
    ax.set_title(title, loc="left", fontsize=14, weight="bold", pad=26)
    ax.text(0, 1.01, subtitle, transform=ax.transAxes, fontsize=9, va="bottom")
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Crash records (count)")
    ax.set_xticks(YEARS[::2])
    ax.grid(axis="y", alpha=0.25)
    ax.legend(title="Group (linear trend)", ncol=3, fontsize=8, frameon=False,
              loc="upper center", bbox_to_anchor=(0.5, -0.17))
    footnote = ("2012 and 2026 partial years excluded. 30.94% of included records have no standard borough and "
                "are shown as Unknown/nonstandard. Counts are not exposure-adjusted; total rows fell by 98,568 "
                "from 2019 to 2020.")
    fig.subplots_adjust(left=0.1, right=0.98, top=0.86, bottom=0.29)
    fig.text(0.1, 0.045, footnote, fontsize=8, va="bottom", wrap=True)
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_share_option(frame: pd.DataFrame) -> None:
    plan = json.loads((OUT / "plan_3.json").read_text())
    counts = frame.groupby(["year", "group"]).size().rename("crash_count").reset_index()
    annual_totals = counts.groupby("year")["crash_count"].sum().rename("citywide_crash_count")
    groups = sorted(counts["group"].unique())
    values = pd.MultiIndex.from_product([YEARS, groups], names=["year", "group"]).to_frame(index=False)
    values = values.merge(counts, on=["year", "group"], how="left")
    values["crash_count"] = values["crash_count"].fillna(0).astype(int)
    values = values.merge(annual_totals, on="year", how="left")
    values["share"] = values["crash_count"] / values["citywide_crash_count"]
    values["share_percent"] = values["share"] * 100
    x = np.asarray(YEARS, dtype=float)
    slopes: dict[str, float] = {}
    intercepts: dict[str, float] = {}
    for group, rows in values.groupby("group"):
        fit = np.polyfit(x, rows.sort_values("year")["share_percent"].to_numpy(dtype=float), 1)
        slopes[group], intercepts[group] = float(fit[0]), float(fit[1])
    values["trend_slope_percentage_points_per_year"] = values["group"].map(slopes)
    values["fitted_share_percent"] = values.apply(
        lambda row: slopes[row["group"]] * row["year"] + intercepts[row["group"]], axis=1
    )
    values.to_csv(OUT / "values_3.csv", index=False)

    display_groups = sorted(groups, key=lambda group: -slopes[group])
    fig, ax = plt.subplots(figsize=(11, 7.2))
    palette = plt.get_cmap("tab10")
    for index, group in enumerate(display_groups):
        rows = values[values["group"] == group].sort_values("year")
        color = "#777777" if group == "Unknown/nonstandard" else palette(index % 10)
        ax.plot(rows["year"], rows["share_percent"], marker="o", linewidth=1.7, color=color,
                label=f"{group} ({slopes[group]:+.3f} pp/yr)")
        ax.plot(rows["year"], rows["fitted_share_percent"], linestyle="--", linewidth=1.1,
                color=color, alpha=0.75)
    ax.set_title("Annual share of reported NYC crashes by borough, 2013–2025",
                 loc="left", fontsize=14, weight="bold", pad=26)
    ax.text(0, 1.01,
            "Population: all reported crash records; denominator is all NYC crash records in each year.",
            transform=ax.transAxes, fontsize=9, va="bottom")
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Share of NYC crash records (%)")
    ax.set_xticks(YEARS[::2])
    ax.grid(axis="y", alpha=0.25)
    ax.legend(title="Group (linear share trend)", ncol=3, fontsize=8, frameon=False,
              loc="upper center", bbox_to_anchor=(0.5, -0.17))
    footnote = ("2012 and 2026 partial years excluded. 30.94% of included records have no standard borough and "
                "are retained as Unknown/nonstandard. Shares are not exposure-adjusted; total rows fell by "
                "98,568 from 2019 to 2020, so the denominator change can shift shares.")
    fig.subplots_adjust(left=0.1, right=0.98, top=0.86, bottom=0.29)
    fig.text(0.1, 0.045, footnote, fontsize=8, va="bottom", wrap=True)
    fig.savefig(OUT / "option_3.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


for option_id, column in ((1, "borough"), (2, "zip_code")):
    plot_option(option_id, column, load_population(column))
plot_share_option(load_population("borough"))
