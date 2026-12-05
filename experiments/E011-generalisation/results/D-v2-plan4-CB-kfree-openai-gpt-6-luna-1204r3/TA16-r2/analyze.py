import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
factor_columns = ", ".join(f"contributing_factor_vehicle_{i}" for i in range(1, 6))
con = duckdb.connect()
data = con.execute(
    f"""
    SELECT year(crash_date) AS year,
           {factor_columns}
    FROM read_parquet(?)
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    """,
    [str(ROOT / "data" / "crashes.parquet")],
).fetchdf()

factor_cols = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
normalized = data[factor_cols].apply(lambda col: col.astype("string").str.strip().str.casefold())
data["alcohol_reported"] = normalized.eq("alcohol involvement").any(axis=1)
annual = (
    data.groupby("year", as_index=False)
    .agg(alcohol_reported_crashes=("alcohol_reported", "sum"), all_crashes=("alcohol_reported", "size"))
    .sort_values("year")
)
annual["share_alcohol_reported"] = annual["alcohol_reported_crashes"] / annual["all_crashes"]
annual["share_percent"] = annual["share_alcohol_reported"] * 100
annual.to_csv(OUT / "values_1.csv", index=False, float_format="%.8f")
annual.to_csv(OUT / "values_2.csv", index=False, float_format="%.8f")

plt.figure(figsize=(11, 6.4))
plt.bar(annual["year"], annual["alcohol_reported_crashes"], color="#3569a8")
plt.xticks(annual["year"].astype(int), rotation=45)
plt.ylabel("Crash rows")
plt.xlabel("Calendar year")
plt.title("Annual count of NYC police-reported crashes listing alcohol involvement\n(all crash rows; 2013–2025)", fontsize=13, pad=22)
plt.suptitle("Reported contributing factors may be blank or Unspecified; this is not all actual alcohol-involved crashes.",
             fontsize=9, y=0.93)
plt.grid(axis="y", alpha=0.25)
plt.tight_layout(rect=(0, 0, 1, 0.90))
plt.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close()

plt.figure(figsize=(11, 6.4))
plt.plot(annual["year"], annual["share_percent"], marker="o", linewidth=2.2, color="#a6403a")
plt.xticks(annual["year"].astype(int), rotation=45)
plt.ylabel("Percent of all crash rows")
plt.xlabel("Calendar year")
plt.title("Share of NYC police-reported crashes listing alcohol involvement\n(denominator: all crash rows in year; 2013–2025)", fontsize=13, pad=22)
plt.suptitle("Reported contributing factors may be blank or Unspecified; this is not the true share involving alcohol.",
             fontsize=9, y=0.93)
plt.grid(alpha=0.25)
plt.tight_layout(rect=(0, 0, 1, 0.90))
plt.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close()

print(annual.to_string(index=False))
