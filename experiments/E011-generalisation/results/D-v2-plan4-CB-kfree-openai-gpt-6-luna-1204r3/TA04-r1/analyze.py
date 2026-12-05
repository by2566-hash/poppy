import os

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data", "crashes.parquet")
FACTOR_COLS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = {
    "", "unknown", "unspecified", "not reported", "not known", "not applicable",
    "n/a", "na", "none", "null", "nan", "-",
}
YEARS = list(range(2013, 2026))
TARGET = "driver inattention/distraction"


con = duckdb.connect()
cols = ", ".join(["crash_date"] + FACTOR_COLS)
path_sql = DATA.replace("'", "''")
data = con.execute(
    f"SELECT {cols} FROM read_parquet('{path_sql}') "
    "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
).fetchdf()
data["year"] = data["crash_date"].dt.year


def normalized(series):
    return series.astype("string").str.strip().str.lower()


def informative(series):
    value = normalized(series)
    impossible = value.str.fullmatch(r"[-+]?\d+(\.\d+)?|\W+").fillna(False)
    return series.notna() & ~value.isin(UNKNOWN) & ~impossible


factor_values = {col: normalized(data[col]) for col in FACTOR_COLS}
informative_by_col = {col: informative(data[col]) for col in FACTOR_COLS}
data["has_informative_factor"] = pd.concat(informative_by_col, axis=1).any(axis=1)
data["distraction_identified"] = pd.concat(
    {col: factor_values[col].eq(TARGET).fillna(False) for col in FACTOR_COLS}, axis=1
).any(axis=1)

summary = []
for year in YEARS:
    year_data = data[data["year"] == year]
    identified = int(year_data["distraction_identified"].sum())
    all_crashes = len(year_data)
    informative_crashes = int(year_data["has_informative_factor"].sum())
    eligible_identified = int(
        (year_data["distraction_identified"] & year_data["has_informative_factor"]).sum()
    )
    share = eligible_identified / informative_crashes if informative_crashes else float("nan")
    summary.append(
        {
            "year": year,
            "distraction_identified_crashes": identified,
            "all_crash_rows": all_crashes,
            "share_numerator": eligible_identified,
            "informative_factor_crash_rows": informative_crashes,
            "share": share,
            "share_percent": 100 * share,
        }
    )

values = pd.DataFrame(summary)
checks = pd.read_csv(os.path.join(OUT, "check_1.csv"), dtype=str).set_index("fact")["value"]
for row in summary:
    year = row["year"]
    assert row["all_crash_rows"] == int(checks[f"year_{year}_row_count"])
    assert row["informative_factor_crash_rows"] == int(
        checks[f"year_{year}_rows_with_at_least_one_informative_factor"]
    )

values[
    ["year", "distraction_identified_crashes", "all_crash_rows"]
].to_csv(os.path.join(OUT, "values_1.csv"), index=False)
values[
    ["year", "share_numerator", "informative_factor_crash_rows", "share", "share_percent"]
].to_csv(os.path.join(OUT, "values_2.csv"), index=False)


def make_chart(y, ylabel, title, subtitle, filename, footnote, percent=False):
    fig, ax = plt.subplots(figsize=(10, 5.8))
    ax.plot(values["year"], values[y], marker="o", linewidth=2.2, color="#276678")
    ax.set_xticks(YEARS)
    ax.set_xticklabels([str(y) for y in YEARS], rotation=45, ha="right")
    ax.set_ylabel(ylabel)
    ax.set_xlabel("Crash year")
    ax.grid(axis="y", alpha=0.25)
    if percent:
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda val, _: f"{val:.1f}%"))
        ax.set_ylim(bottom=0)
    else:
        ax.set_ylim(bottom=0)
    fig.suptitle(title, fontsize=14, fontweight="bold", y=0.97)
    ax.set_title(subtitle, fontsize=9, color="#444444", pad=12)
    fig.text(
        0.5,
        0.015,
        f"Source: NYC police-reported crash records. {footnote} Partial years 2012 and 2026 are excluded.",
        ha="center",
        fontsize=8,
        color="#555555",
    )
    fig.tight_layout(rect=[0, 0.05, 1, 0.91])
    fig.savefig(os.path.join(OUT, filename), dpi=180, bbox_inches="tight")
    plt.close(fig)


make_chart(
    "distraction_identified_crashes",
    "Crashes",
    "Police-recorded distraction-attributed crashes per year",
    "All police-reported NYC crashes, one row per crash | Complete years 2013–2025",
    "option_1.png",
    "Contributing-factor attribution is incomplete.",
)
make_chart(
    "share_percent",
    "Share of eligible crash rows",
    "Share of informative-factor crashes attributed to distraction",
    "NYC police-reported crashes with at least one informative factor | Complete years 2013–2025",
    "option_2.png",
    "Share is conditional on informative factors being recorded; attribution is incomplete.",
    percent=True,
)
