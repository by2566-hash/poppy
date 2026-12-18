from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
VEHICLE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN_TEXT = {
    "", "UNKNOWN", "UNKN", "UNSPECIFIED", "NOT SPECIFIED", "NOT REPORTED",
    "N/A", "NA", "N.A.", "NONE", "NULL", "MISSING", "UNK",
}
YEARS = list(range(2013, 2026))


def normalized(series):
    return series.astype("string").str.strip().str.upper()


def unknown_mask(series):
    return series.isna() | normalized(series).isin(UNKNOWN_TEXT)


def truck_mask(frame):
    is_truck = pd.Series(False, index=frame.index)
    for col in VEHICLE_COLS:
        values = normalized(frame[col]).fillna("")
        is_truck |= values.str.contains("TRUCK", regex=False) | values.str.startswith("LARGE COM VEH")
    return is_truck


def main():
    fields = ["crash_date", "number_of_persons_killed", *VEHICLE_COLS]
    frame = duckdb.connect().execute(
        "SELECT " + ", ".join(fields)
        + f" FROM read_parquet('{(ROOT / 'data' / 'crashes.parquet').as_posix()}')"
    ).df()
    frame["crash_date"] = pd.to_datetime(frame["crash_date"], errors="coerce")
    frame["year"] = frame["crash_date"].dt.year
    frame["killed"] = pd.to_numeric(frame["number_of_persons_killed"], errors="coerce")
    frame = frame.loc[frame["year"].isin(YEARS)].copy()
    frame["truck"] = truck_mask(frame)
    frame["fatal_known"] = frame["killed"].notna() & frame["killed"].ge(0)
    frame["fatal"] = frame["fatal_known"] & frame["killed"].gt(0)

    # Option 1: absolute annual count of truck-coded fatal crashes.
    fatal_truck = frame.loc[frame["fatal"] & frame["truck"]]
    counts1 = fatal_truck.groupby("year").size().reindex(YEARS, fill_value=0)
    values1 = pd.DataFrame({"year": YEARS, "fatal_truck_involved_crashes": counts1.to_numpy()})
    values1.to_csv(OUT / "values_1.csv", index=False)
    fig, ax = plt.subplots(figsize=(10, 5.8))
    ax.plot(values1["year"], values1["fatal_truck_involved_crashes"], marker="o", linewidth=2.2, color="#225ea8")
    ax.set(title="Annual fatal-crash count involving truck-coded vehicles\nNYC police-reported crashes, complete years 2013–2025", xlabel="Crash year", ylabel="Fatal crash rows")
    ax.set_ylim(bottom=0)
    ax.set_xticks(YEARS)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    fig.text(0.01, 0.01, "Truck-coded: any vehicle field contains TRUCK or starts LARGE COM VEH. Counts are not exposure-adjusted; involvement is not causation, and unknown codes can hide involvement.", fontsize=8)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / "option_1.png", dpi=180)
    plt.close(fig)

    # Option 2: truck-identified portion of all known fatal crash rows, with
    # wholly unclassified vehicle status retained as a separate denominator group.
    fatal_rows = frame.loc[frame["fatal"]].copy()
    all_type_unknown = pd.Series(True, index=fatal_rows.index)
    for col in VEHICLE_COLS:
        all_type_unknown &= unknown_mask(fatal_rows[col])
    fatal_rows["status"] = "No truck identified"
    fatal_rows.loc[fatal_rows["truck"], "status"] = "Truck identified"
    fatal_rows.loc[all_type_unknown, "status"] = "Unknown vehicle type"
    count2 = fatal_rows.groupby(["year", "status"]).size().unstack(fill_value=0).reindex(YEARS, fill_value=0)
    labels = ["Truck identified", "No truck identified", "Unknown vehicle type"]
    for label in labels:
        if label not in count2.columns:
            count2[label] = 0
    count2 = count2[labels]
    denominators2 = count2.sum(axis=1)
    shares2 = count2.div(denominators2, axis=0).mul(100)
    values2 = pd.DataFrame({
        "year": YEARS,
        "all_fatal_crash_rows": denominators2.to_numpy(),
        "truck_identified_fatal_crash_rows": count2["Truck identified"].to_numpy(),
        "no_truck_identified_fatal_crash_rows": count2["No truck identified"].to_numpy(),
        "unknown_vehicle_type_fatal_crash_rows": count2["Unknown vehicle type"].to_numpy(),
        "truck_identified_share_pct": shares2["Truck identified"].to_numpy(),
        "no_truck_identified_share_pct": shares2["No truck identified"].to_numpy(),
        "unknown_vehicle_type_share_pct": shares2["Unknown vehicle type"].to_numpy(),
    })
    values2.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")
    fig, ax = plt.subplots(figsize=(10, 5.8))
    bottoms = pd.Series(0.0, index=shares2.index)
    colors = ["#d7301f", "#74a9cf", "#bdbdbd"]
    for label, color in zip(labels, colors):
        ax.bar(YEARS, shares2[label], bottom=bottoms, label=label, color=color, width=0.78)
        bottoms += shares2[label]
    ax.set(title="Truck-identified share of fatal crash rows\nAll NYC police-reported fatal crashes, complete years 2013–2025", xlabel="Crash year", ylabel="Share of fatal crash rows (%)", ylim=(0, 100))
    ax.set_xticks(YEARS)
    ax.tick_params(axis="x", rotation=45)
    ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.20))
    ax.grid(axis="y", alpha=0.2)
    fig.text(0.01, 0.01, "Vehicle-code composition among fatal crashes, not truck risk; rows with all five codes missing/unknown stay in the denominator as Unknown.", fontsize=8)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(OUT / "option_2.png", dpi=180)
    plt.close(fig)

    # Option 3: fatal-crash share among truck-coded crashes with known death count.
    truck_known = frame.loc[frame["truck"] & frame["fatal_known"]]
    values3 = truck_known.groupby("year").agg(
        truck_coded_crash_rows=("fatal", "size"),
        fatal_truck_coded_crash_rows=("fatal", "sum"),
    ).reindex(YEARS, fill_value=0).reset_index(names="year")
    values3["fatal_crash_share_pct"] = (
        values3["fatal_truck_coded_crash_rows"] / values3["truck_coded_crash_rows"] * 100
    )
    values3.to_csv(OUT / "values_3.csv", index=False, float_format="%.6f")
    fig, ax = plt.subplots(figsize=(10, 5.8))
    ax.plot(values3["year"], values3["fatal_crash_share_pct"], marker="o", linewidth=2.2, color="#238b45")
    ax.set(title="Fatal-crash share among truck-coded crashes\nNYC police-reported truck-coded crashes with known fatality status, 2013–2025", xlabel="Crash year", ylabel="Fatal crash rows / truck-coded crash rows (%)")
    ax.set_ylim(bottom=0)
    ax.set_xticks(YEARS)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    fig.text(0.01, 0.01, "Not exposure-adjusted risk or causation. Fatal means number_of_persons_killed > 0; three truck-coded rows with missing death counts are excluded from both numerator and denominator.", fontsize=8)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / "option_3.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    main()
