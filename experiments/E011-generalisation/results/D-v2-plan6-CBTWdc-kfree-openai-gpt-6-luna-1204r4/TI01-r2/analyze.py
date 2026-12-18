from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
PRIVATE_CAR_LABELS = {
    "PASSENGER VEHICLE", "SEDAN", "2 DR SEDAN", "4 DR SEDAN", "COUPE", "HATCHBACK",
    "STATION WAGON", "SPORT UTILITY / STATION WAGON", "STATION WAGON/SPORT UTILITY VEHICLE",
    "SUV", "SUV /", "SW/SUV",
}


def make_option(option_id, metric_kind, injured=None):
    columns = ["crash_date", "number_of_persons_killed"]
    if injured is not None:
        columns.append("number_of_persons_injured")
    columns.extend(TYPE_COLS)
    con = duckdb.connect()
    df = con.execute(
        "SELECT " + ", ".join(columns)
        + f" FROM read_parquet('{DATA.as_posix()}') "
        + "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
    ).df()
    df["year"] = pd.to_datetime(df["crash_date"]).dt.year
    taxi = pd.Series(False, index=df.index)
    passenger_car = pd.Series(False, index=df.index)
    for col in TYPE_COLS:
        labels = df[col].fillna("").astype(str).str.strip().str.upper()
        taxi |= labels.str.contains("TAXI", regex=False)
        passenger_car |= labels.isin(PRIVATE_CAR_LABELS)
    outcome_cols = ["number_of_persons_killed"]
    if injured is not None:
        outcome_cols.append("number_of_persons_injured")
    valid_outcome = df[outcome_cols].notna().all(axis=1)
    if metric_kind == "injury_or_death":
        affected = (df["number_of_persons_injured"] > 0) | (df["number_of_persons_killed"] > 0)
        title_metric = "Crash rows with ≥1 person injured or killed"
        filename = "option_1"
        y_label = "Share of group crash rows (%)"
        footer = "Crash-row proportion, not risk per trip; passenger-car labels do not verify private use; groups overlap."
        csv_filename = "values_1.csv"
    else:
        affected = df["number_of_persons_killed"] > 0
        title_metric = "Crash rows with ≥1 person killed"
        filename = "option_2"
        y_label = "Share of group crash rows (%)"
        footer = "Crash-row proportion, not risk per trip or vehicle-specific fatality risk; groups overlap."
        csv_filename = "values_2.csv"

    pieces = []
    for group, mask in (("Taxi-coded crash", taxi), ("Passenger-car-coded crash", passenger_car)):
        piece = df.loc[mask & valid_outcome, ["year"]].copy()
        piece["group"] = group
        piece["outcome"] = affected.loc[piece.index].astype(bool).to_numpy()
        pieces.append(piece)
    classified = pd.concat(pieces, ignore_index=True)
    result = (
        classified.groupby(["year", "group"], as_index=False)
        .agg(crash_rows_denominator=("outcome", "size"), outcome_crash_rows_numerator=("outcome", "sum"))
    )
    result["share_percent"] = 100 * result["outcome_crash_rows_numerator"] / result["crash_rows_denominator"]
    years = pd.DataFrame({"year": range(2013, 2026)})
    groups = pd.DataFrame({"group": ["Taxi-coded crash", "Passenger-car-coded crash"]})
    result = years.merge(groups, how="cross").merge(result, on=["year", "group"], how="left")
    result.to_csv(OUT / csv_filename, index=False, float_format="%.6f")

    colors = {"Taxi-coded crash": "#d95f02", "Passenger-car-coded crash": "#1b75bb"}
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    for group in groups["group"]:
        sub = result[result["group"] == group]
        ax.plot(sub["year"], sub["share_percent"], marker="o", linewidth=2.2,
                markersize=5, label=group, color=colors[group])
    ax.set_title(f"{title_metric}\nTaxi-coded vs passenger-car-coded NYC crash rows, 2013–2025", fontsize=14, pad=14)
    ax.set_xlabel("Crash year")
    ax.set_ylabel(y_label)
    ax.set_xticks(range(2013, 2026, 1))
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.28)
    ax.legend(frameon=False, loc="best")
    fig.text(0.5, 0.015, footer, ha="center", fontsize=9, color="#444444")
    fig.tight_layout(rect=(0, 0.055, 1, 1))
    fig.savefig(OUT / f"{filename}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    make_option(1, "injury_or_death", injured=True)
    make_option(2, "fatal", injured=None)
