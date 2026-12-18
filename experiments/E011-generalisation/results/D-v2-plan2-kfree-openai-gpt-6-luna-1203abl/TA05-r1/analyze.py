import csv
import re
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
SUV_PATTERN = re.compile(r"\bSUV\b|SPORT\s+UTILITY", re.I)
CAR_PATTERN = re.compile(r"\b(PASSENGER\s+VEHICLE|SEDAN|COUPE|HATCHBACK|CAR|2\s*DR|4\s*DR)\b", re.I)


def is_suv(value):
    return bool(value and SUV_PATTERN.search(value.strip()))


def is_car(value):
    return bool(value and CAR_PATTERN.search(value.strip()))


def load_data(outcomes):
    columns = [*TYPE_COLUMNS, *outcomes]
    sql_columns = ", ".join(f'"{name}"' for name in columns)
    con = duckdb.connect()
    return con.execute(
        f"SELECT {sql_columns} FROM read_parquet(?)",
        [str(PARQUET)],
    ).fetchdf()


def memberships(df):
    values = df[TYPE_COLUMNS].fillna("").astype(str)
    has_suv = values.apply(lambda col: col.map(is_suv)).any(axis=1)
    has_car = values.apply(lambda col: col.map(is_car)).any(axis=1)
    return {"SUV-involved": has_suv, "Regular-car-involved": has_car}


def save_chart1(values):
    colors = ["#176B87", "#D58B25"]
    fig, ax = plt.subplots(figsize=(8.2, 5.2))
    bars = ax.bar(values["group"], values["mean_persons_injured_per_crash"], color=colors, width=0.58)
    ax.bar_label(bars, labels=[f"{v:.3f}" for v in values["mean_persons_injured_per_crash"]], padding=5, fontsize=11)
    ax.set_ylabel("Mean persons injured per crash")
    ax.set_title("Mean persons injured per SUV- or regular-car-involved crash\nNYC police-reported crashes, 2012–2026")
    ax.text(0.5, -0.19, "Crash-level totals cannot be attributed to a specific vehicle; no mileage or vehicle exposure denominator.",
            transform=ax.transAxes, ha="center", va="top", fontsize=9, color="#444444", wrap=True)
    ax.set_ylim(0, max(values["mean_persons_injured_per_crash"]) * 1.2)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def save_chart2(values):
    colors = ["#176B87", "#D58B25"]
    fig, ax = plt.subplots(figsize=(8.2, 5.2))
    bars = ax.bar(values["group"], values["percent_crashes_with_injury_or_death"], color=colors, width=0.58)
    ax.bar_label(bars, labels=[f"{v:.1f}%" for v in values["percent_crashes_with_injury_or_death"]], padding=5, fontsize=11)
    ax.set_ylabel("Crashes with ≥1 person injured or killed (%)")
    ax.set_title("Crashes with any injury or death among SUV- or regular-car-involved crashes\nNYC police-reported crashes, 2012–2026")
    ax.text(0.5, -0.19, "Crash-level outcome cannot be attributed to a specific vehicle; no mileage or vehicle exposure denominator.",
            transform=ax.transAxes, ha="center", va="top", fontsize=9, color="#444444", wrap=True)
    ax.set_ylim(0, max(values["percent_crashes_with_injury_or_death"]) * 1.2)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    df1 = load_data(["number_of_persons_injured"])
    groups1 = memberships(df1)
    rows1 = []
    for group, mask in groups1.items():
        selected = df1.loc[mask, "number_of_persons_injured"].dropna()
        rows1.append({
            "group": group,
            "injured_persons_total": int(selected.sum()),
            "crashes_with_nonmissing_injury_count": int(selected.shape[0]),
            "mean_persons_injured_per_crash": float(selected.mean()),
        })
    values1 = pd.DataFrame(rows1)
    values1.to_csv(OUT / "values_1.csv", index=False, float_format="%.8f")
    save_chart1(values1)

    df2 = load_data(["number_of_persons_injured", "number_of_persons_killed"])
    groups2 = memberships(df2)
    complete = df2["number_of_persons_injured"].notna() & df2["number_of_persons_killed"].notna()
    any_casualty = (df2["number_of_persons_injured"] > 0) | (df2["number_of_persons_killed"] > 0)
    rows2 = []
    for group, mask in groups2.items():
        selected = mask & complete
        denominator = int(selected.sum())
        numerator = int((selected & any_casualty).sum())
        rows2.append({
            "group": group,
            "crashes_with_injury_or_death": numerator,
            "crashes_with_complete_injury_and_death_counts": denominator,
            "percent_crashes_with_injury_or_death": 100.0 * numerator / denominator,
        })
    values2 = pd.DataFrame(rows2)
    values2.to_csv(OUT / "values_2.csv", index=False, float_format="%.8f")
    save_chart2(values2)


if __name__ == "__main__":
    main()
