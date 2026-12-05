from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


OUT = Path("out")
DATA = Path("data/crashes.parquet")

# The final plans use complete calendar years only and identify motorcycles
# only through an explicit normalized MOTORCYCLE vehicle-type code.
vehicle_columns = [f"vehicle_type_code{i}" for i in range(1, 6)]
motorcycle_match = " OR ".join(
    f"upper(trim(coalesce(\"{column}\", ''))) = 'MOTORCYCLE'"
    for column in vehicle_columns
)
data_path = str(DATA).replace("'", "''")
con = duckdb.connect()
annual = con.execute(f"""
    SELECT
      year(crash_date) AS year,
      count(*) AS all_reported_crash_records,
      sum(CASE WHEN {motorcycle_match} THEN 1 ELSE 0 END)::BIGINT AS motorcycle_crash_records
    FROM read_parquet('{data_path}')
    WHERE crash_date >= DATE '2013-01-01' AND crash_date <= DATE '2025-12-31'
    GROUP BY year(crash_date)
    ORDER BY year
""").df()
annual["share_of_all_crash_records_pct"] = (
    annual["motorcycle_crash_records"] / annual["all_reported_crash_records"] * 100
)

# Each values file contains exactly the plotted yearly measure plus its
# numerator/denominator context to make the plotted data auditable.
annual.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")
annual.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

years = annual["year"]
population_note = "NYC police-reported crash records; complete calendar years 2013–2025"
limitation_note = (
    "Only explicit MOTORCYCLE vehicle-type codes are identified; 31,323 records (about 1.5%) "
    "have all five vehicle-type fields missing/unknown/blank or generic OTHER. No travel-exposure adjustment."
)

fig, ax = plt.subplots(figsize=(10.5, 5.8))
ax.plot(years, annual["motorcycle_crash_records"], marker="o", linewidth=2.2, color="#176B87")
ax.set_title(
    "Annual count of crashes explicitly listing a motorcycle\n" + population_note,
    loc="left", fontsize=14, weight="bold", pad=16,
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash records")
ax.set_xticks(years)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.spines[["top", "right"]].set_visible(False)
fig.text(0.01, 0.01, limitation_note, ha="left", va="bottom", fontsize=8.5, wrap=True)
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10.5, 5.8))
ax.plot(years, annual["share_of_all_crash_records_pct"], marker="o", linewidth=2.2, color="#C05A27")
ax.set_title(
    "Share of reported crashes explicitly listing a motorcycle\n" + population_note,
    loc="left", fontsize=14, weight="bold", pad=16,
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Motorcycle-listed crash records (% of all crash records)")
ax.set_xticks(years)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.spines[["top", "right"]].set_visible(False)
fig.text(0.01, 0.01, limitation_note, ha="left", va="bottom", fontsize=8.5, wrap=True)
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print(annual.to_string(index=False, formatters={"share_of_all_crash_records_pct": "{:.3f}".format}))
