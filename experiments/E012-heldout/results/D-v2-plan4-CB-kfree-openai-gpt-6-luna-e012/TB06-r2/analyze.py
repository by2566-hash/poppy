import json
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
YEARS = list(range(2013, 2026))
UNKNOWN_WORDS = {"", "unknown", "unspecified", "not known", "not provided", "n/a", "na", "null"}
NYC_ZIP_RANGES = [
    (10001, 10292), (10301, 10314), (10451, 10475), (11101, 11109),
    (11201, 11256), (11354, 11385), (11411, 11436), (11691, 11697),
]
NYC_ZIP_EXCEPTIONS = {11004, 11005}


def is_nyc_zip(value):
    if len(value) != 5 or not value.isdigit():
        return False
    number = int(value)
    return number in NYC_ZIP_EXCEPTIONS or any(low <= number <= high for low, high in NYC_ZIP_RANGES)


def load_annual_counts(column):
    con = duckdb.connect()
    parquet_literal = str(PARQUET).replace("'", "''")
    con.execute(
        f"CREATE VIEW crashes AS SELECT crash_date, {column} FROM read_parquet('{parquet_literal}')"
    )
    rows = con.execute(
        f"""
        SELECT year(crash_date)::INTEGER AS yr,
               trim(CAST({column} AS VARCHAR)) AS raw_group,
               count(*)::BIGINT AS crashes
        FROM crashes
        WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
        GROUP BY 1, 2
        """
    ).fetchall()
    con.close()

    records = []
    for year, raw_group, count in rows:
        normalized = "" if raw_group is None else raw_group.strip()
        is_unknown = normalized.lower() in UNKNOWN_WORDS
        if column == "zip_code" and not is_unknown:
            is_unknown = not is_nyc_zip(normalized)
        group = "Unknown" if is_unknown else normalized
        records.append((year, group, int(count)))
    annual = pd.DataFrame(records, columns=["year", "geography", "crashes"])
    annual = annual.groupby(["year", "geography"], as_index=False)["crashes"].sum()
    pivot = annual.pivot(index="geography", columns="year", values="crashes").reindex(columns=YEARS, fill_value=0).fillna(0)
    return pivot.astype(int)


def fit_slope(counts):
    return float(np.polyfit(np.asarray(YEARS, dtype=float), counts.to_numpy(dtype=float), 1)[0])


def render_bar(df, metric_col, value_label, title, subtitle, path, top_n=None):
    named = df.loc[df["geography"] != "Unknown"].sort_values(metric_col, ascending=False)
    if top_n is not None:
        named = named.head(top_n)
    plotted = named.sort_values(metric_col, ascending=True)
    height = max(4.8, 0.38 * len(plotted) + 1.8)
    fig, ax = plt.subplots(figsize=(10.5, height))
    ax.barh(plotted["geography"], plotted[metric_col], color="#2878A5")
    ax.axvline(0, color="#555555", linewidth=0.8)
    ax.set_xlabel(value_label)
    ax.set_ylabel("Borough" if "borough" in title.lower() else "Five-digit ZIP code")
    ax.set_title(title, loc="left", fontsize=14, fontweight="bold", pad=18)
    fig.text(0.125, 0.945, subtitle, ha="left", va="top", fontsize=9, color="#444444")
    ax.grid(axis="x", alpha=0.22)
    ax.set_axisbelow(True)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return set(named["geography"])


def main():
    borough = load_annual_counts("borough")
    borough_rows = []
    for geography, counts in borough.iterrows():
        borough_rows.append({
            "geography": geography,
            "slope_crashes_per_year": fit_slope(counts),
            "cagr_2013_2025_pct": ((counts[2025] / counts[2013]) ** (1 / 12) - 1) * 100 if counts[2013] else np.nan,
            **{f"crashes_{year}": int(counts[year]) for year in YEARS},
        })
    borough_summary = pd.DataFrame(borough_rows)
    borough_summary["is_named_location"] = borough_summary["geography"] != "Unknown"
    borough_summary = borough_summary.sort_values("slope_crashes_per_year", ascending=False)
    borough_summary.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")
    render_bar(
        borough_summary, "slope_crashes_per_year", "Linear trend slope (crash records per year)",
        "Linear trend in annual crash-row counts by NYC borough, 2013–2025",
        "Recorded counts only, not exposure-adjusted; 30.9% of complete-year rows lack borough and are grouped as Unknown.",
        OUT / "option_1.png",
    )

    borough_summary.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")
    render_bar(
        borough_summary, "cagr_2013_2025_pct", "Compound annual change in crash-row count (%)",
        "Compound annual change in recorded crashes by NYC borough, 2013–2025",
        "CAGR uses the 2013 crash-row count as its base; counts are not exposure-adjusted and 30.9% of rows lack borough.",
        OUT / "option_2.png",
    )

    zip_counts = load_annual_counts("zip_code")
    zip_rows = []
    for geography, counts in zip_counts.iterrows():
        zip_rows.append({
            "geography": geography,
            "slope_crashes_per_year": fit_slope(counts),
            **{f"crashes_{year}": int(counts[year]) for year in YEARS},
        })
    zip_summary = pd.DataFrame(zip_rows)
    zip_summary["is_named_location"] = zip_summary["geography"] != "Unknown"
    zip_summary = zip_summary.sort_values("slope_crashes_per_year", ascending=False)
    zip_summary.to_csv(OUT / "values_3.csv", index=False, float_format="%.6f")
    render_bar(
        zip_summary, "slope_crashes_per_year", "Linear trend slope (crash records per year)",
        "Highest linear-trend slopes in annual crash counts by NYC ZIP code, 2013–2025",
        "ZIP codes are a geographic proxy, not neighborhoods; 31.1% lack a valid NYC ZIP (including suspect 10000 codes), and counts are not exposure-adjusted.",
        OUT / "option_3.png", top_n=15,
    )

    # Keep a lightweight machine-readable record of the exact final plans used.
    for option_id in (1, 2, 3):
        with (OUT / f"plan_{option_id}.json").open() as f:
            json.load(f)


if __name__ == "__main__":
    main()
