from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
YEARS = list(range(2017, 2026))
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
TARGET = "Driver Inattention/Distraction"
UNKNOWN = {
    "", "unknown", "unk", "unspecified", "not specified", "not reported",
    "not known", "n/a", "na", "none", "null", "missing", "not applicable", "illnes",
}


def missing_like(value):
    if pd.isna(value):
        return True
    text = str(value).strip()
    return text.casefold() in UNKNOWN or text.isdigit()


def make_chart(data, path, title, subtitle, metric_col, ylabel, percent=False):
    fig, ax = plt.subplots(figsize=(10, 5.8))
    ax.plot(data["year"], data[metric_col], color="#1f6f8b", marker="o", linewidth=2.5)
    ax.set_xticks(data["year"])
    ax.set_xlabel("Calendar year of crash")
    ax.set_ylabel(ylabel)
    ax.set_title(title, loc="left", fontsize=14, weight="bold", pad=30)
    ax.text(0, 1.015, subtitle, transform=ax.transAxes, ha="left", va="bottom", fontsize=9, color="#555555")
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    if percent:
        ax.set_ylim(bottom=0)
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{x:.0f}%"))
    else:
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    columns = ", ".join(["crash_date"] + FACTORS)
    frame = duckdb.query(
        f"SELECT {columns} FROM read_parquet('{ROOT / 'data' / 'crashes.parquet'}')"
    ).df()
    frame["year"] = pd.to_datetime(frame["crash_date"]).dt.year
    frame = frame[frame["year"].isin(YEARS)].copy()
    frame["any_usable_factor"] = frame[FACTORS].apply(
        lambda row: any(not missing_like(value) for value in row), axis=1
    )
    frame["has_distraction_factor"] = frame[FACTORS].apply(
        lambda row: any(
            not pd.isna(value) and str(value).strip() == TARGET for value in row
        ),
        axis=1,
    )

    records = []
    for year, group in frame.groupby("year", sort=True):
        records.append({
            "year": int(year),
            "all_crash_rows": int(len(group)),
            "crashes_with_usable_factor": int(group["any_usable_factor"].sum()),
            "crashes_with_distraction_factor": int(group["has_distraction_factor"].sum()),
        })
    summary = pd.DataFrame(records)
    summary["pct_all_crashes"] = 100 * summary["crashes_with_distraction_factor"] / summary["all_crash_rows"]
    summary["pct_usable_factor_crashes"] = 100 * summary["crashes_with_distraction_factor"] / summary["crashes_with_usable_factor"]

    option1 = summary[["year", "all_crash_rows", "crashes_with_distraction_factor", "pct_all_crashes"]].copy()
    option1.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")
    make_chart(
        option1,
        OUT / "option_1.png",
        "Share of all NYC police-reported crashes with a recorded distraction factor",
        "2017–2025; exact 'Driver Inattention/Distraction' match in any of five factor slots; not a measure of all actual distraction",
        "pct_all_crashes",
        "Crash rows with recorded factor (% of all crash rows)",
        percent=True,
    )

    option2 = summary[["year", "crashes_with_usable_factor", "crashes_with_distraction_factor", "pct_usable_factor_crashes"]].copy()
    option2.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")
    make_chart(
        option2,
        OUT / "option_2.png",
        "Share of factor-documented NYC crashes with a recorded distraction factor",
        "2017–2025; denominator requires at least one usable factor entry; recorded attribution, not actual distraction prevalence",
        "pct_usable_factor_crashes",
        "Crash rows with recorded factor (% of factor-documented crashes)",
        percent=True,
    )

    option3 = summary[["year", "crashes_with_distraction_factor"]].copy()
    option3.to_csv(OUT / "values_3.csv", index=False)
    make_chart(
        option3,
        OUT / "option_3.png",
        "Annual count of NYC crash reports with a recorded distraction factor",
        "2017–2025; each crash counted once for any exact match in five factor slots; incomplete factor reporting and crash volume affect counts",
        "crashes_with_distraction_factor",
        "Police-reported crash rows",
        percent=False,
    )


if __name__ == "__main__":
    main()
