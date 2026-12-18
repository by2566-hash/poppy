import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


OUT = Path("out")
START = "2013-01-01"
END_EXCLUSIVE = "2026-01-01"
FACTOR_COLUMNS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]


def write_csv(path, rows, fieldnames):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def analyze():
    con = duckdb.connect()
    dates = con.execute(
        f"""SELECT year(crash_date) AS year, count(*) AS crash_records
            FROM read_parquet('data/crashes.parquet')
            WHERE crash_date >= DATE '{START}' AND crash_date < DATE '{END_EXCLUSIVE}'
            GROUP BY year ORDER BY year"""
    ).df()
    years = pd.DataFrame({"year": range(2013, 2026)})
    annual = years.merge(dates, on="year", how="left").fillna({"crash_records": 0})
    annual["crash_records"] = annual["crash_records"].astype("int64")
    rows = annual.to_dict("records")
    write_csv(OUT / "values_1.csv", rows, ["year", "crash_records"])

    factors_sql = ", ".join(FACTOR_COLUMNS)
    factor_match = " OR ".join(
        f"lower(trim(coalesce({col}, ''))) = 'pavement slippery'" for col in FACTOR_COLUMNS
    )
    slippery = con.execute(
        f"""SELECT year(crash_date) AS year,
                   count(*) AS crash_records,
                   count(*) FILTER (WHERE {factor_match}) AS slippery_factor_crash_records
            FROM read_parquet('data/crashes.parquet')
            WHERE crash_date >= DATE '{START}' AND crash_date < DATE '{END_EXCLUSIVE}'
            GROUP BY year ORDER BY year"""
    ).df()
    factors = years.merge(slippery, on="year", how="left").fillna(
        {"crash_records": 0, "slippery_factor_crash_records": 0}
    )
    factors["crash_records"] = factors["crash_records"].astype("int64")
    factors["slippery_factor_crash_records"] = factors["slippery_factor_crash_records"].astype("int64")
    factors["slippery_factor_share_pct"] = (
        factors["slippery_factor_crash_records"] / factors["crash_records"] * 100
    )
    write_csv(
        OUT / "values_2.csv",
        factors.to_dict("records"),
        ["year", "crash_records", "slippery_factor_crash_records", "slippery_factor_share_pct"],
    )

    plt.figure(figsize=(11, 5.8))
    plt.plot(annual["year"], annual["crash_records"], marker="o", linewidth=2.2, color="#276FBF")
    plt.xticks(annual["year"], rotation=45)
    plt.ylabel("Police-reported crash records")
    plt.xlabel("Calendar year")
    plt.title("Annual NYC police-reported motor vehicle crash records, 2013–2025", loc="left", weight="bold")
    plt.suptitle("Crash-record volume, not weather-specific risk; no weather or driving-exposure denominator", x=0.125, y=0.94, ha="left", fontsize=10)
    plt.grid(axis="y", alpha=0.25)
    plt.tight_layout(rect=(0, 0, 1, 0.91))
    plt.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close()

    plt.figure(figsize=(11, 5.8))
    plt.plot(factors["year"], factors["slippery_factor_share_pct"], marker="o", linewidth=2.2, color="#D97706")
    plt.xticks(factors["year"], rotation=45)
    plt.ylabel("Crash records with explicit factor (%)")
    plt.xlabel("Calendar year")
    plt.title("Share of NYC police-reported crash records with a reported ‘Pavement Slippery’ factor, 2013–2025", loc="left", weight="bold")
    plt.suptitle("Not a rain measure: missing/unspecified factors remain in the denominator and are not called dry", x=0.125, y=0.94, ha="left", fontsize=10)
    plt.grid(axis="y", alpha=0.25)
    plt.tight_layout(rect=(0, 0, 1, 0.91))
    plt.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close()


if __name__ == "__main__":
    analyze()
