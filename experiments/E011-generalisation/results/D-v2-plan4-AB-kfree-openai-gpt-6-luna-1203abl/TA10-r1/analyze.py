from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = str(ROOT / "data" / "crashes.parquet")
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]


def main():
    con = duckdb.connect()
    types = ", ".join(f'"{col}"' for col in TYPE_COLS)
    parquet_sql = PARQUET.replace("'", "''")
    motor_checks = " OR ".join(
        f"contains(upper(trim(coalesce(\"{col}\", ''))), 'MOTORCYCLE')" for col in TYPE_COLS
    )
    query = f"""
        SELECT year(crash_date) AS year,
               count(*) AS all_crash_rows,
               count(*) FILTER (WHERE {motor_checks}) AS motorcycle_crash_rows
        FROM read_parquet('{parquet_sql}')
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
        GROUP BY 1
        ORDER BY 1
    """
    df = con.execute(query).df()
    con.close()
    df["share_pct"] = 100 * df["motorcycle_crash_rows"] / df["all_crash_rows"]
    if df["year"].tolist() != list(range(2013, 2026)):
        raise RuntimeError("Expected all complete years 2013-2025")

    df[["year", "motorcycle_crash_rows", "all_crash_rows"]].to_csv(
        OUT / "values_1.csv", index=False
    )
    df[["year", "motorcycle_crash_rows", "all_crash_rows", "share_pct"]].to_csv(
        OUT / "values_2.csv", index=False, float_format="%.6f"
    )

    plt.figure(figsize=(10, 5.8))
    plt.bar(df["year"], df["motorcycle_crash_rows"], color="#d66b2c", width=0.72)
    plt.title("NYC police-reported crashes identified as motorcycle-involved\nAnnual crash-row count")
    plt.suptitle(
        "Complete years 2013–2025 • counts are not adjusted for motorcycle travel or reporting changes",
        y=0.93,
        fontsize=9,
        color="#555555",
    )
    plt.xlabel("Crash year")
    plt.ylabel("Motorcycle-coded crash rows")
    plt.xticks(df["year"], rotation=45)
    plt.grid(axis="y", alpha=0.25)
    plt.tight_layout(rect=(0, 0, 1, 0.9))
    plt.savefig(OUT / "option_1.png", dpi=180)
    plt.close()

    plt.figure(figsize=(10, 5.8))
    plt.plot(df["year"], df["share_pct"], color="#245b87", marker="o", linewidth=2)
    plt.title("Share of all NYC police-reported crash rows identified as motorcycle-involved")
    plt.suptitle(
        "Complete years 2013–2025 • vehicle-type unknowns remain in the denominator and may lower the share",
        y=0.94,
        fontsize=9,
        color="#555555",
    )
    plt.xlabel("Crash year")
    plt.ylabel("Motorcycle-coded rows (% of all crash rows)")
    plt.xticks(df["year"], rotation=45)
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout(rect=(0, 0, 1, 0.9))
    plt.savefig(OUT / "option_2.png", dpi=180)
    plt.close()


if __name__ == "__main__":
    main()
