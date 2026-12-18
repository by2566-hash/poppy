import re

import duckdb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


YEARS = list(range(2013, 2026))
DATA = "data/crashes.parquet"


def slope(values):
    return float(np.polyfit(np.asarray(YEARS, dtype=float), np.asarray(values, dtype=float), 1)[0])


def missing(value):
    if value is None:
        return True
    text = str(value).strip()
    return not text or text.upper() in {
        "UNKNOWN", "UNKN", "N/A", "NA", "NONE", "NULL", "NOT REPORTED", "UNSPECIFIED"
    }


def get_counts():
    con = duckdb.connect()
    raw = con.execute("""
        SELECT year(crash_date) AS year, borough, zip_code
        FROM read_parquet('data/crashes.parquet')
        WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    """).df()
    raw["borough_group"] = raw["borough"].map(
        lambda value: "Unknown" if missing(value) else str(value).strip().upper()
    )

    def zip_group(value):
        if missing(value):
            return "Unknown"
        text = str(value).strip()
        if re.fullmatch(r"\d{5}", text) and text not in {"00000", "10000", "99999"}:
            return text
        return "Invalid ZIP"

    raw["zip_group"] = raw["zip_code"].map(zip_group)
    borough_counts = raw.groupby(["borough_group", "year"]).size().rename("annual_crash_rows").reset_index()
    zip_counts = raw.groupby(["zip_group", "year"]).size().rename("annual_crash_rows").reset_index()
    return borough_counts, zip_counts


def build_panel(counts, group_column, eligible_groups):
    panel = pd.MultiIndex.from_product(
        [eligible_groups, YEARS], names=[group_column, "year"]
    ).to_frame(index=False)
    panel = panel.merge(counts, on=[group_column, "year"], how="left")
    panel["annual_crash_rows"] = panel["annual_crash_rows"].fillna(0).astype(int)
    slopes = panel.groupby(group_column)["annual_crash_rows"].apply(slope).rename("slope_rows_per_year")
    panel = panel.join(slopes, on=group_column)
    ranks = slopes.sort_values(ascending=False).rank(method="min", ascending=False).astype(int)
    panel["slope_rank"] = panel[group_column].map(ranks)
    return panel


def make_chart(panel, group_column, locations, output_path, title, subtitle, note):
    fig, ax = plt.subplots(figsize=(12, 7))
    color_cycle = plt.rcParams["axes.prop_cycle"].by_key()["color"]
    for index, location in enumerate(locations):
        rows = panel[panel[group_column] == location].sort_values("year")
        rate = rows["slope_rows_per_year"].iloc[0]
        ax.plot(
            rows["year"], rows["annual_crash_rows"], marker="o", linewidth=2,
            color=color_cycle[index % len(color_cycle)],
            label=f"{location} (OLS slope {rate:+,.1f} rows/year)",
        )
    ax.set_xticks(YEARS[::2] + ([YEARS[-1]] if YEARS[-1] not in YEARS[::2] else []))
    ax.set_xlabel("Calendar year")
    ax.set_ylabel("Police-reported crash rows")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(loc="best", frameon=False, fontsize=9)
    fig.suptitle(title, x=0.08, y=0.98, ha="left", fontsize=14, fontweight="bold")
    fig.text(0.08, 0.935, subtitle, ha="left", va="top", fontsize=10)
    fig.text(0.08, 0.025, note, ha="left", va="bottom", fontsize=8, wrap=True)
    fig.tight_layout(rect=[0.05, 0.08, 0.99, 0.90])
    fig.savefig(output_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    borough_counts, zip_counts = get_counts()
    borough_groups = sorted(borough_counts["borough_group"].unique())
    borough_panel = build_panel(borough_counts, "borough_group", borough_groups)
    borough_panel = borough_panel.rename(columns={"borough_group": "location"})
    borough_panel.to_csv("out/values_1.csv", index=False)
    make_chart(
        borough_panel, "location", borough_groups, "out/option_1.png",
        "Borough: OLS trend in annual police-reported crash-row counts, 2013–2025",
        "Population: all crash rows in complete calendar years; missing borough retained as Unknown",
        "Limitation: borough is missing for about 20–38% of records by year; changes in assignment can affect apparent trends. Counts are not adjusted for traffic exposure.",
    )

    zip_groups = sorted(zip_counts["zip_group"].unique())
    zip_panel = build_panel(zip_counts, "zip_group", zip_groups)
    location_slopes = zip_panel.groupby("zip_group")["slope_rows_per_year"].first()
    reported_zips = [
        group for group in location_slopes.index
        if re.fullmatch(r"\d{5}", group) and group not in {"00000", "10000", "99999"}
    ]
    top_zips = location_slopes.loc[reported_zips].sort_values(ascending=False).head(5).index.tolist()
    shown_groups = top_zips
    zip_panel["location"] = zip_panel["zip_group"]
    zip_panel["slope_rank"] = zip_panel["zip_group"].map(
        {value: rank for rank, value in enumerate(location_slopes.loc[reported_zips].sort_values(ascending=False).index, 1)}
    )
    plotted = zip_panel[zip_panel["location"].isin(shown_groups)].copy()
    plotted.to_csv("out/values_2.csv", index=False)
    make_chart(
        plotted, "location", shown_groups, "out/option_2.png",
        "ZIP code: OLS trend in annual police-reported crash-row counts, 2013–2025",
        "Population: all crash rows in complete calendar years; top five eligible reported ZIPs by fitted slope",
        "Limitation: about 20–38% of records by year have missing/unusable ZIP; unassigned records are retained in checks but not plotted or ranked. Anomalous 10000 values are excluded from ZIP locations; counts are not exposure-adjusted.",
    )

    for label, panel, group in (("borough", borough_panel, "location"), ("ZIP", zip_panel, "zip_group")):
        ranked = panel.groupby(group)["slope_rows_per_year"].first().sort_values(ascending=False)
        if label == "borough":
            print(f"Borough slopes: {ranked.to_dict()}")
        else:
            eligible = [value for value in ranked.index if re.fullmatch(r"\d{5}", value)]
            print(f"Top five reported ZIP slopes: {ranked.loc[eligible].head(5).to_dict()}")


if __name__ == "__main__":
    main()
