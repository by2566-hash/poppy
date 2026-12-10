from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "crashes.parquet"
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
truck_checks = " OR ".join(
    f"UPPER(TRIM(COALESCE({column}, ''))) LIKE '%TRUCK%'"
    for column in VEHICLE_COLUMNS
)
con = duckdb.connect()
path = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{path}')")
df = con.execute(f"""
    SELECT EXTRACT(year FROM crash_date)::INTEGER AS year,
           COUNT(*) AS all_crash_rows,
           COUNT(*) FILTER (
               WHERE number_of_persons_killed > 0
                 AND ({truck_checks})
           ) AS deadly_truck_involved_crashes
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY 1
    ORDER BY 1
""").df()
df["share_pct"] = df["deadly_truck_involved_crashes"] / df["all_crash_rows"] * 100

values_1 = df[["year", "deadly_truck_involved_crashes", "all_crash_rows"]].copy()
values_1.to_csv(OUT / "values_1.csv", index=False)
values_2 = df[["year", "deadly_truck_involved_crashes", "all_crash_rows", "share_pct"]].copy()
values_2.to_csv(OUT / "values_2.csv", index=False)

plt.figure(figsize=(10, 5.7))
plt.plot(df["year"], df["deadly_truck_involved_crashes"], marker="o", linewidth=2, color="#176b87")
plt.title("Annual count of deadly truck-coded crashes in New York City", loc="left", fontsize=14, weight="bold", pad=30)
plt.suptitle("Police-reported crashes; at least one person killed and a vehicle type code contains ‘TRUCK’\nComplete calendar years 2013–2025", x=0.125, y=0.93, ha="left", fontsize=9, color="#555555")
plt.xlabel("Crash year")
plt.ylabel("Crash rows")
plt.xticks(df["year"], rotation=45)
plt.grid(axis="y", alpha=0.25)
plt.figtext(0.125, 0.015, "Limitation: code-based truck identification may vary by year and misses unreported or differently coded vehicles; association is not causation.", fontsize=8, color="#555555")
plt.tight_layout(rect=[0, 0.06, 1, 0.87])
plt.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close()

plt.figure(figsize=(10, 5.7))
plt.plot(df["year"], df["share_pct"], marker="o", linewidth=2, color="#b34b3c")
plt.title("Share of NYC crash rows that were deadly and truck-coded", loc="left", fontsize=14, weight="bold", pad=30)
plt.suptitle("Numerator: at least one person killed and a vehicle type code contains ‘TRUCK’; denominator: all police-reported crash rows\nComplete calendar years 2013–2025", x=0.125, y=0.93, ha="left", fontsize=9, color="#555555")
plt.xlabel("Crash year")
plt.ylabel("Share of all crash rows (%)")
plt.xticks(df["year"], rotation=45)
plt.grid(axis="y", alpha=0.25)
plt.figtext(0.125, 0.015, "Limitation: code-based truck identification may vary by year and misses unreported or differently coded vehicles; association is not causation.", fontsize=8, color="#555555")
plt.tight_layout(rect=[0, 0.06, 1, 0.87])
plt.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close()

print(df.to_string(index=False))
