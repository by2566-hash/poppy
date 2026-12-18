from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
FACTOR_MATCH = " OR ".join(f"coalesce({name} = 'Pavement Slippery', false)" for name in FACTORS)


def main():
    con = duckdb.connect()
    parquet = str(ROOT / "data" / "crashes.parquet").replace("'", "''")
    query = f"""
        SELECT year(crash_date) AS year,
               count(*) AS crash_rows,
               count(*) FILTER (WHERE {FACTOR_MATCH}) AS pavement_slippery_factor_crashes
        FROM read_parquet('{parquet}')
        WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
        GROUP BY 1 ORDER BY 1
    """
    data = con.execute(query).fetchdf()
    expected_years = pd.DataFrame({"year": list(range(2013, 2026))})
    data = expected_years.merge(data, on="year", how="left").fillna(0)
    data["crash_rows"] = data["crash_rows"].astype("int64")
    data["pavement_slippery_factor_crashes"] = data["pavement_slippery_factor_crashes"].astype("int64")
    data["share_percent"] = data["pavement_slippery_factor_crashes"] / data["crash_rows"] * 100

    count_values = data[["year", "crash_rows", "pavement_slippery_factor_crashes"]]
    count_values.to_csv(OUT / "values_1.csv", index=False)
    share_values = data[["year", "pavement_slippery_factor_crashes", "crash_rows", "share_percent"]]
    share_values.to_csv(OUT / "values_2.csv", index=False)

    plt.rcParams.update({"font.size": 10, "axes.titlesize": 11, "axes.labelsize": 10})
    fig, ax = plt.subplots(figsize=(10.5, 5.4))
    ax.plot(data["year"], data["pavement_slippery_factor_crashes"], marker="o", linewidth=2.2, color="#176B87")
    ax.set_xticks(data["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.set_ylabel("Crash reports")
    ax.set_xlabel("Crash year")
    ax.grid(axis="y", alpha=0.25)
    fig.suptitle("Annual count of NYC police-reported crashes citing 'Pavement Slippery'\n(2013–2025)", y=0.98, fontsize=14)
    ax.set_title("One crash counted once if any of five contributing-factor fields exactly matches the label", pad=10)
    fig.text(0.5, 0.015, "Not a direct rain measure: no weather or traffic-exposure data; factor 1 missingness changed sharply in 2013–2017.", ha="center", fontsize=9)
    fig.tight_layout(rect=(0, 0.06, 1, 0.91))
    fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10.5, 5.4))
    ax.plot(data["year"], data["share_percent"], marker="o", linewidth=2.2, color="#A34721")
    ax.set_xticks(data["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.set_ylabel("Share of crash reports (%)")
    ax.set_xlabel("Crash year")
    ax.grid(axis="y", alpha=0.25)
    fig.suptitle("Annual share of NYC police-reported crashes citing 'Pavement Slippery'\n(2013–2025)", y=0.98, fontsize=14)
    ax.set_title("Denominator: all NYC crash reports in that year; numerator counts a crash once across five factor fields", pad=10)
    fig.text(0.5, 0.015, "Not a direct rain measure: no weather or traffic-exposure data; factor 1 missingness changed sharply in 2013–2017.", ha="center", fontsize=9)
    fig.tight_layout(rect=(0, 0.06, 1, 0.91))
    fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
