from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


OUT = Path("out")
PARQUET = "data/crashes.parquet"
YEARS = range(2013, 2026)
UNKNOWN_ZIPS = {"", "UNKNOWN", "UNK", "N/A", "NA", "NULL", "NONE", "NOT KNOWN"}


def load(option_id):
    outcome_columns = {
        1: [],
        2: ["number_of_persons_killed"],
        3: ["number_of_persons_injured", "number_of_persons_killed"],
    }[option_id]
    columns = ["CAST(crash_date AS DATE) AS crash_date",
               "CAST(zip_code AS VARCHAR) AS zip_code"] + outcome_columns
    con = duckdb.connect()
    df = con.execute(
        f"SELECT {', '.join(columns)} FROM read_parquet('{PARQUET}')"
    ).df()
    df["year"] = pd.to_datetime(df["crash_date"]).dt.year
    zip_text = df["zip_code"].fillna("").str.strip()
    valid_zip = (
        ~zip_text.str.upper().isin(UNKNOWN_ZIPS)
        & ~zip_text.isin({"00000", "99999"})
        & zip_text.str.fullmatch(r"\d{5}", na=False)
    )
    df["zip_code"] = zip_text
    df = df[df["year"].isin(YEARS) & valid_zip].copy()
    for column in outcome_columns:
        df = df[df[column].notna()]
    return df, outcome_columns


def build_option(option_id, metric_name, title, value_column, subtitle):
    df, outcomes = load(option_id)
    if option_id == 1:
        grouped = df.groupby("zip_code", as_index=False).size()
        grouped = grouped.rename(columns={"size": "crash_rows"})
        grouped["metric_value"] = grouped["crash_rows"]
        grouped["metric"] = "police-reported crashes"
    elif option_id == 2:
        grouped = df.groupby("zip_code", as_index=False).agg(
            crash_rows=("number_of_persons_killed", "size"),
            metric_value=("number_of_persons_killed", "sum"),
        )
        grouped["metric"] = "persons killed"
    else:
        df["casualties"] = df["number_of_persons_injured"] + df["number_of_persons_killed"]
        grouped = df.groupby("zip_code", as_index=False).agg(
            crash_rows=("casualties", "size"),
            metric_value=("casualties", "sum"),
        )
        grouped["metric"] = "persons injured plus killed"

    grouped = grouped.sort_values(["metric_value", "zip_code"], ascending=[False, True])
    grouped.insert(0, "rank", range(1, len(grouped) + 1))
    grouped["years"] = "2013-2025"
    grouped.to_csv(OUT / f"values_{option_id}.csv", index=False)

    shown = grouped.head(15).sort_values("metric_value", ascending=True)
    fig_height = max(6.0, len(shown) * 0.36)
    fig, ax = plt.subplots(figsize=(10, fig_height))
    bars = ax.barh(shown["zip_code"], shown["metric_value"], color="#256b8e")
    ax.set_xlabel(metric_name)
    ax.set_ylabel("ZIP code")
    ax.set_title(title, loc="left", fontsize=14, weight="bold", pad=34)
    ax.text(0, 1.015, subtitle, transform=ax.transAxes, fontsize=9,
            color="#454545", va="bottom")
    ax.bar_label(bars, padding=3, fmt="%.0f", fontsize=8)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="x", alpha=0.22)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"option {option_id}: rows={len(df):,}; ZIPs={len(grouped)}; top={grouped.iloc[0].to_dict()}")


build_option(
    1,
    "Crash rows",
    "Police-reported crash counts by ZIP code, NYC (2013–2025)",
    "crash_rows",
    "ZIP-known crashes only; volume is not exposure-adjusted risk (30.95% of candidate rows lack ZIP).",
)
build_option(
    2,
    "Persons killed",
    "Reported persons killed by crash ZIP code, NYC (2013–2025)",
    "persons_killed",
    "ZIP-known records with a reported killed count; no traffic/population exposure denominator.",
)
build_option(
    3,
    "Persons injured plus killed",
    "Reported injured plus killed by crash ZIP code, NYC (2013–2025)",
    "persons_injured_plus_killed",
    "ZIP-known records with both outcome counts reported; no traffic/population exposure denominator.",
)
