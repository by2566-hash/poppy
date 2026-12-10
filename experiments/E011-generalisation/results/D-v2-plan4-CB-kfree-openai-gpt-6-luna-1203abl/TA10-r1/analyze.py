from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]


def main():
    con = duckdb.connect()
    sql = f"""
        SELECT crash_date, {', '.join(VEHICLE_COLUMNS)}
        FROM read_parquet(?)
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
    """
    crashes = con.execute(sql, [str(DATA)]).df()
    crashes["year"] = pd.to_datetime(crashes["crash_date"]).dt.year
    motorcycle_code = pd.DataFrame(
        {
            column: crashes[column].astype("string").str.strip().str.upper().eq("MOTORCYCLE").fillna(False)
            for column in VEHICLE_COLUMNS
        }
    )
    crashes["motorcycle_coded"] = motorcycle_code.any(axis=1)

    values = (
        crashes.groupby("year", as_index=False)
        .agg(
            motorcycle_coded_crashes=("motorcycle_coded", "sum"),
            total_crash_rows=("motorcycle_coded", "size"),
        )
        .sort_values("year")
    )
    values["motorcycle_crashes_per_1000_crash_rows"] = (
        values["motorcycle_coded_crashes"] / values["total_crash_rows"] * 1000
    )
    values.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")
    values.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

    plt.figure(figsize=(11.5, 6.5))
    plt.bar(values["year"], values["motorcycle_coded_crashes"], color="#276FBF", width=0.72)
    plt.title("Police-reported NYC crashes coded as involving a motorcycle, 2013–2025", loc="left", fontsize=15, pad=18)
    plt.suptitle("Annual count; one crash row counted once when any vehicle-type slot is exactly MOTORCYCLE after normalization", x=0.125, y=0.93, ha="left", fontsize=9.5, color="#444444")
    plt.xlabel("Crash year")
    plt.ylabel("Motorcycle-coded crash rows")
    plt.xticks(values["year"])
    plt.grid(axis="y", alpha=0.25)
    plt.figtext(0.125, 0.015, "Limitation: counts rely on recorded vehicle-type codes and do not measure motorcycle exposure; coding omissions can miss crashes.", ha="left", fontsize=9, color="#444444")
    plt.tight_layout(rect=(0, 0.05, 1, 0.89))
    plt.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close()

    plt.figure(figsize=(11.5, 6.5))
    plt.plot(
        values["year"],
        values["motorcycle_crashes_per_1000_crash_rows"],
        color="#C4472D",
        marker="o",
        linewidth=2.4,
        markersize=5,
    )
    plt.title("Motorcycle-coded crashes per 1,000 police-reported NYC crashes, 2013–2025", loc="left", fontsize=15, pad=18)
    plt.suptitle("All crash rows are the denominator; numerator requires an exact normalized MOTORCYCLE code in any vehicle-type slot", x=0.125, y=0.93, ha="left", fontsize=9.5, color="#444444")
    plt.xlabel("Crash year")
    plt.ylabel("Motorcycle-coded crashes per 1,000 crash rows")
    plt.xticks(values["year"])
    plt.grid(alpha=0.25)
    plt.figtext(0.125, 0.015, "Limitation: this is a share of reported crashes, not a risk per motorcycle trip, rider, or vehicle mile; coding omissions can miss involvement.", ha="left", fontsize=9, color="#444444")
    plt.tight_layout(rect=(0, 0.05, 1, 0.89))
    plt.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close()


if __name__ == "__main__":
    main()
