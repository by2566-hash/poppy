from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
SELECTED = ["crash_date", "number_of_persons_injured", *VEHICLE_COLUMNS]


def vehicle_group(value):
    if pd.isna(value):
        return None
    text = str(value).strip().upper()
    if text in {"", "UNKNOWN", "UNK", "UNSPECIFIED", "NOT REPORTED", "N/A", "NA", "NULL", "NONE", "-", "0"}:
        return None
    if "SUV" in text or "SPORT UTILITY" in text:
        return "SUV-involved"
    if "SEDAN" in text or text == "PASSENGER VEHICLE":
        return "regular-car-involved"
    return None


def build_results():
    columns = ", ".join(f'"{column}"' for column in SELECTED)
    crashes = duckdb.connect().execute(
        f"SELECT {columns} FROM read_parquet(?)", [str(ROOT / "data" / "crashes.parquet")]
    ).fetchdf()
    crashes["crash_date"] = pd.to_datetime(crashes["crash_date"], errors="coerce")
    crashes = crashes[crashes["crash_date"].notna() & crashes["number_of_persons_injured"].notna()].copy()
    crashes["year"] = crashes["crash_date"].dt.year.astype(int)
    for column in VEHICLE_COLUMNS:
        crashes[column + "_group"] = crashes[column].map(vehicle_group)
    group_columns = [column + "_group" for column in VEHICLE_COLUMNS]
    crashes["SUV-involved"] = crashes[group_columns].eq("SUV-involved").any(axis=1)
    crashes["regular-car-involved"] = crashes[group_columns].eq("regular-car-involved").any(axis=1)

    records = []
    for year in sorted(crashes["year"].unique()):
        year_rows = crashes[crashes["year"] == year]
        for label, mask in (
            ("SUV-involved", year_rows["SUV-involved"]),
            ("regular-car-involved", year_rows["regular-car-involved"]),
        ):
            group_rows = year_rows[mask]
            denominator = len(group_rows)
            injuries = int(group_rows["number_of_persons_injured"].sum())
            crashes_with_injury = int(group_rows["number_of_persons_injured"].gt(0).sum())
            records.append(
                {
                    "year": int(year),
                    "vehicle_group": label,
                    "crash_rows": denominator,
                    "persons_injured": injuries,
                    "mean_persons_injured_per_crash": injuries / denominator,
                    "crashes_with_injury": crashes_with_injury,
                    "share_crashes_with_injury": crashes_with_injury / denominator,
                }
            )
    return pd.DataFrame(records)


def draw_chart(values, metric_column, title, ylabel, footnote, path, percent=False):
    fig, ax = plt.subplots(figsize=(11, 6.2))
    styles = {
        "SUV-involved": {"color": "#b23a48", "marker": "o", "label": "SUV-involved crashes"},
        "regular-car-involved": {"color": "#28666e", "marker": "s", "label": "Regular-car-involved crashes"},
    }
    for group, style in styles.items():
        series = values[values["vehicle_group"] == group].sort_values("year")
        y = series[metric_column] * (100 if percent else 1)
        ax.plot(series["year"], y, linewidth=2.2, markersize=5, **style)
    ax.set_title(title, loc="left", fontsize=15, fontweight="bold", pad=16)
    ax.set_xlabel("Crash year")
    ax.set_ylabel(ylabel)
    ax.set_ylim(0, 50) if percent else ax.set_ylim(bottom=0)
    ax.set_xticks(sorted(values["year"].unique()))
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", color="#d9d9d9", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="best")
    fig.text(0.01, 0.01, footnote, ha="left", va="bottom", fontsize=8, color="#444444", wrap=True)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    values = build_results()
    option1 = values[["year", "vehicle_group", "crash_rows", "persons_injured", "mean_persons_injured_per_crash"]]
    option2 = values[["year", "vehicle_group", "crash_rows", "crashes_with_injury", "share_crashes_with_injury"]]
    option1.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")
    option2.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")
    common_note = (
        "SUV/regular-car groups are code-based proxies; combined station-wagon/SUV labels are included. "
        "Crashes with both groups count in both. Crash-level association, not vehicle-specific risk. "
        "2012 covers Jul-Dec; 2026 covers Jan 1-Jun 11."
    )
    draw_chart(
        values,
        "mean_persons_injured_per_crash",
        "Mean persons injured per NYC crash involving an SUV or regular car",
        "Persons injured per crash",
        common_note,
        OUT / "option_1.png",
    )
    draw_chart(
        values,
        "share_crashes_with_injury",
        "Share of NYC crashes involving an SUV or regular car with any injury",
        "Crashes with ≥1 person injured (%)",
        common_note,
        OUT / "option_2.png",
        percent=True,
    )


if __name__ == "__main__":
    main()
