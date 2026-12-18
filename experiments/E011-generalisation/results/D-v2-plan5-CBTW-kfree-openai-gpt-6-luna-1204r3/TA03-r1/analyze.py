from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
any_unsafe_speed = " OR ".join(f"{c} = 'Unsafe Speed'" for c in FACTORS)
con = duckdb.connect()
values = con.execute(
    f"""
    SELECT
      year(crash_date)::INTEGER AS year,
      count(*)::BIGINT AS all_crash_rows,
      count(*) FILTER (WHERE {any_unsafe_speed})::BIGINT AS unsafe_speed_crash_rows
    FROM read_parquet(?)
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY 1
    ORDER BY 1
    """,
    [str(DATA)],
).fetchdf()
values["share_unsafe_speed_crashes"] = values["unsafe_speed_crash_rows"] / values["all_crash_rows"]
values["share_unsafe_speed_crashes_percent"] = 100 * values["share_unsafe_speed_crashes"]
values.to_csv(OUT / "values_1.csv", index=False)
values.to_csv(OUT / "values_2.csv", index=False)

plt.figure(figsize=(10, 5.8))
plt.plot(values["year"], values["unsafe_speed_crash_rows"], marker="o", linewidth=2.2, color="#b13c32")
plt.xticks(values["year"], rotation=45)
plt.ylabel("Crash reports")
plt.xlabel("Crash year")
plt.title("Crash reports with an 'Unsafe Speed' contributing factor, NYC\n2013–2025")
plt.suptitle("Distinct police-reported crashes; any of five contributing-factor fields; 2026 partial year excluded", y=0.94, fontsize=9)
plt.grid(axis="y", alpha=0.25)
plt.figtext(0.5, 0.015, "Limitation: factor reporting changed sharply in 2015–2016; counts indicate recorded classifications, not all speeding crashes.", ha="center", fontsize=8)
plt.tight_layout(rect=[0, 0.05, 1, 0.88])
plt.savefig(OUT / "option_1.png", dpi=180)
plt.close()

plt.figure(figsize=(10, 5.8))
plt.plot(values["year"], values["share_unsafe_speed_crashes_percent"], marker="o", linewidth=2.2, color="#286f8e")
plt.xticks(values["year"], rotation=45)
plt.ylabel("Share of all crash reports (%)")
plt.xlabel("Crash year")
plt.title("Share of NYC crash reports with an 'Unsafe Speed' contributing factor\n2013–2025")
plt.suptitle("Denominator: all police-reported crashes per year, including unknown factor fields; any of five fields", y=0.94, fontsize=9)
plt.grid(axis="y", alpha=0.25)
plt.figtext(0.5, 0.015, "Limitation: factor reporting changed sharply in 2015–2016; a recorded share is not the true prevalence of speeding.", ha="center", fontsize=8)
plt.tight_layout(rect=[0, 0.05, 1, 0.88])
plt.savefig(OUT / "option_2.png", dpi=180)
plt.close()
