import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{DATA.as_posix()}')")

years_filter = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"

crash_rows = con.execute(
    f"""
    SELECT year(crash_date) AS year, count(*) AS reported_crashes
    FROM crashes
    WHERE {years_filter}
    GROUP BY 1 ORDER BY 1
    """
).fetchall()

with (OUT / "values_1.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["year", "reported_crashes"])
    writer.writerows(crash_rows)

plt.figure(figsize=(10, 5.8))
plt.plot([r[0] for r in crash_rows], [r[1] for r in crash_rows], marker="o", color="#286090", linewidth=2)
plt.title("Annual police-reported crash counts\nNYC crashes dated 2013–2025")
plt.suptitle("No weather or exposure data: counts do not measure rain-related crash risk", y=0.94, fontsize=10)
plt.xlabel("Calendar year")
plt.ylabel("Police-reported crash rows")
plt.xticks([r[0] for r in crash_rows], rotation=45)
plt.grid(axis="y", alpha=0.25)
plt.tight_layout(rect=(0, 0, 1, 0.88))
plt.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close()

injury_rows = con.execute(
    f"""
    SELECT year(crash_date) AS year,
           sum(number_of_persons_injured) AS reported_persons_injured,
           count(*) AS crash_rows,
           count(*) FILTER (WHERE number_of_persons_injured IS NULL) AS injury_values_missing
    FROM crashes
    WHERE {years_filter}
    GROUP BY 1 ORDER BY 1
    """
).fetchall()

with (OUT / "values_2.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["year", "reported_persons_injured", "crash_rows", "injury_values_missing"])
    writer.writerows(injury_rows)

plt.figure(figsize=(10, 5.8))
plt.plot([r[0] for r in injury_rows], [r[1] for r in injury_rows], marker="o", color="#a64b2a", linewidth=2)
plt.title("Annual total of reported persons injured\nNYC police-reported crashes dated 2013–2025")
plt.suptitle("NULL injury values omitted; no weather or exposure data to estimate rain-related risk", y=0.94, fontsize=10)
plt.xlabel("Calendar year")
plt.ylabel("Sum of persons reported injured")
plt.xticks([r[0] for r in injury_rows], rotation=45)
plt.grid(axis="y", alpha=0.25)
plt.tight_layout(rect=(0, 0, 1, 0.88))
plt.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close()

con.close()
