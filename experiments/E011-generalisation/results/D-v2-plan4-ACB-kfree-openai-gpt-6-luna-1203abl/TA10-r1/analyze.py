from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
YEARS = list(range(2013, 2026))
TYPE_MATCH = " OR ".join(
    f"UPPER(TRIM(\"{column}\")) = 'MOTORCYCLE'" for column in TYPE_COLUMNS
)

con = duckdb.connect()
con.execute(
    "CREATE VIEW crashes AS SELECT crash_date, " + ", ".join(f'"{c}"' for c in TYPE_COLUMNS)
    + f" FROM read_parquet('{DATA.as_posix()}')"
)
annual = con.execute(
    "SELECT YEAR(crash_date) AS year, COUNT(*) AS all_crash_records, "
    f"COUNT(*) FILTER (WHERE {TYPE_MATCH}) AS recorded_motorcycle_crash_records "
    "FROM crashes WHERE crash_date IS NOT NULL AND YEAR(crash_date) BETWEEN 2013 AND 2025 "
    "GROUP BY year ORDER BY year"
).df()
con.close()

# Include every final-plan year, even if a future file revision has a zero-row year.
annual = pd.DataFrame({"year": YEARS}).merge(annual, on="year", how="left").fillna(0)
annual[["all_crash_records", "recorded_motorcycle_crash_records"]] = annual[
    ["all_crash_records", "recorded_motorcycle_crash_records"]
].astype(int)
annual["recorded_motorcycle_share_percent"] = (
    100 * annual["recorded_motorcycle_crash_records"] / annual["all_crash_records"].replace(0, pd.NA)
)

count_values = annual[["year", "recorded_motorcycle_crash_records"]].copy()
count_values.to_csv(OUT / "values_1.csv", index=False)

share_values = annual[[
    "year", "recorded_motorcycle_crash_records", "all_crash_records", "recorded_motorcycle_share_percent"
]].copy()
share_values.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titleweight": "bold",
    "axes.titlesize": 15,
})

fig, ax = plt.subplots(figsize=(11, 6.3))
ax.plot(
    annual["year"], annual["recorded_motorcycle_crash_records"],
    color="#1f5a7a", marker="o", markersize=5, linewidth=2.6,
)
ax.set_title(
    "NYC crash records with a recorded MOTORCYCLE vehicle type\n"
    "Annual count · police-reported crashes, 2013–2025",
    loc="left", pad=18,
)
ax.set_ylabel("Crash records")
ax.set_xlabel("Calendar year")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", color="#d9e0e5", linewidth=0.8)
ax.set_axisbelow(True)
ax.annotate(
    f"{annual.iloc[0]['recorded_motorcycle_crash_records']:,}",
    (annual.iloc[0]["year"], annual.iloc[0]["recorded_motorcycle_crash_records"]),
    xytext=(6, 9), textcoords="offset points", fontsize=9,
)
ax.annotate(
    f"{annual.iloc[-1]['recorded_motorcycle_crash_records']:,}",
    (annual.iloc[-1]["year"], annual.iloc[-1]["recorded_motorcycle_crash_records"]),
    xytext=(-32, 9), textcoords="offset points", fontsize=9,
)
fig.text(
    0.125, 0.025,
    "Counts require an exact MOTORCYCLE vehicle-type code; missing/unknown codes may omit crashes. "
    "Not a rate per rider or distance travelled.",
    fontsize=8.5, color="#4b5963",
)
fig.tight_layout(rect=(0, 0.065, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(11, 6.3))
ax.plot(
    annual["year"], annual["recorded_motorcycle_share_percent"],
    color="#a14526", marker="o", markersize=5, linewidth=2.6,
)
ax.set_title(
    "Share of NYC police-reported crash records with a recorded MOTORCYCLE type\n"
    "Among all dated crash records · 2013–2025",
    loc="left", pad=18,
)
ax.set_ylabel("Crash records with recorded MOTORCYCLE code (%)")
ax.set_xlabel("Calendar year")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", color="#d9e0e5", linewidth=0.8)
ax.set_axisbelow(True)
ax.set_ylim(bottom=0)
ax.annotate(
    f"{annual.iloc[0]['recorded_motorcycle_share_percent']:.2f}%",
    (annual.iloc[0]["year"], annual.iloc[0]["recorded_motorcycle_share_percent"]),
    xytext=(6, 9), textcoords="offset points", fontsize=9,
)
ax.annotate(
    f"{annual.iloc[-1]['recorded_motorcycle_share_percent']:.2f}%",
    (annual.iloc[-1]["year"], annual.iloc[-1]["recorded_motorcycle_share_percent"]),
    xytext=(-38, 9), textcoords="offset points", fontsize=9,
)
fig.text(
    0.125, 0.025,
    "Denominator is all reported crash records, not motorcycle exposure; missing/unknown type codes "
    "may omit crashes from the numerator.",
    fontsize=8.5, color="#4b5963",
)
fig.tight_layout(rect=(0, 0.065, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
