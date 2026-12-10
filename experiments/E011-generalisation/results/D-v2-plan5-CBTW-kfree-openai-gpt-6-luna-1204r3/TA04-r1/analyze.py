from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

from check_data import FACTORS, KNOWN_NORMALIZED, ROOT, TARGET, missing


OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
START_YEAR = 2013
END_YEAR = 2025


def main():
    con = duckdb.connect()
    fields = ", ".join(["crash_date", *FACTORS])
    df = con.execute(
        f"SELECT {fields} FROM read_parquet(?) WHERE crash_date >= DATE '{START_YEAR}-01-01' "
        f"AND crash_date < DATE '{END_YEAR + 1}-01-01'",
        [str(DATA)],
    ).df()
    df["year"] = pd.to_datetime(df["crash_date"]).dt.year

    target_by_field = pd.DataFrame(
        {col: df[col].map(lambda value: not missing(value) and str(value).strip().casefold() == TARGET.casefold()) for col in FACTORS},
        index=df.index,
    )
    usable_by_field = pd.DataFrame(
        {col: df[col].map(lambda value: not missing(value) and str(value).strip().casefold() in KNOWN_NORMALIZED) for col in FACTORS},
        index=df.index,
    )
    df["has_distraction_factor"] = target_by_field.any(axis=1)
    df["has_recognized_factor"] = usable_by_field.any(axis=1)

    all_rows = df.groupby("year").size().rename("all_crashes")
    distracted = df.groupby("year")["has_distraction_factor"].sum().rename("distraction_factor_crashes")
    known_rows = df[df["has_recognized_factor"]].groupby("year").size().rename("recognized_factor_crashes")
    annual = pd.concat([all_rows, distracted, known_rows], axis=1).fillna(0).astype(int)
    annual["share_of_all_pct"] = annual["distraction_factor_crashes"] / annual["all_crashes"] * 100
    annual["share_of_recognized_pct"] = annual["distraction_factor_crashes"] / annual["recognized_factor_crashes"] * 100

    specs = {
        1: {
            "value": "distraction_factor_crashes",
            "ylabel": "Police-reported distraction-factor crashes",
            "title": "NYC crashes with a reported driver inattention/distraction factor",
            "footnote": "Complete years 2013-2025. Police-reported attribution; missing or unknown factors cannot be counted as distraction.",
            "csv_columns": ["distraction_factor_crashes", "all_crashes"],
        },
        2: {
            "value": "share_of_all_pct",
            "ylabel": "Share of all police-reported crashes (%)",
            "title": "Share of all NYC crashes with driver inattention/distraction reported",
            "footnote": "Complete years 2013-2025. Factor fields may be missing; factor_vehicle_1 reporting shifted sharply in 2016.",
            "csv_columns": ["distraction_factor_crashes", "all_crashes", "share_of_all_pct"],
        },
        3: {
            "value": "share_of_recognized_pct",
            "ylabel": "Share of crashes with recognized factor entry (%)",
            "title": "Distraction share among NYC crashes with a recognized factor entry",
            "footnote": "Complete years 2013-2025. Excludes crashes without any recognized factor; factor reporting shifted sharply in 2016.",
            "csv_columns": ["distraction_factor_crashes", "recognized_factor_crashes", "share_of_recognized_pct"],
        },
    }

    for option_id, spec in specs.items():
        data = annual[spec["csv_columns"]].copy()
        data.insert(0, "year", data.index)
        data.to_csv(OUT / f"values_{option_id}.csv", index=False, float_format="%.6f")

        fig, ax = plt.subplots(figsize=(10.5, 5.8))
        ax.plot(annual.index, annual[spec["value"]], color="#1f6d8f", marker="o", linewidth=2.3, markersize=5)
        ax.set_title(spec["title"], fontsize=14, weight="bold", loc="left", pad=14)
        ax.text(0, 1.015, spec["footnote"], transform=ax.transAxes, fontsize=9, color="#555555", va="bottom")
        ax.set_xlabel("Crash year")
        ax.set_ylabel(spec["ylabel"])
        ax.set_xticks(list(range(START_YEAR, END_YEAR + 1, 1)))
        ax.tick_params(axis="x", rotation=45)
        ax.grid(axis="y", color="#d9d9d9", linewidth=0.8)
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout()
        fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
        plt.close(fig)

    print(annual.to_string(float_format=lambda value: f"{value:.4f}"))


if __name__ == "__main__":
    main()
