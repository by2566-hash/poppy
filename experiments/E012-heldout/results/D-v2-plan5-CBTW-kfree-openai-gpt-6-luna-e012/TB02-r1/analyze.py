from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = {"", "UNKNOWN", "UNSPECIFIED", "NOT APPLICABLE", "N/A", "NA", "NULL", "NONE"}
TARGET = "AGGRESSIVE DRIVING/ROAD RAGE"
YEARS = list(range(2013, 2026))

source = str(PARQUET).replace("'", "''")
factor_sql = ", ".join(f'"{col}"' for col in FACTORS)
con = duckdb.connect()
df = con.execute(
    f"SELECT crash_date, {factor_sql} FROM read_parquet('{source}') "
    "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
).fetchdf()
df["year"] = pd.to_datetime(df["crash_date"]).dt.year

known = pd.Series(False, index=df.index)
tagged = pd.Series(False, index=df.index)
for col in FACTORS:
    value = df[col].astype("string").str.strip().str.upper()
    is_missing = value.isna() | value.isin(UNKNOWN)
    known |= ~is_missing
    tagged |= value.eq(TARGET).fillna(False)

annual = []
for year in YEARS:
    rows = df[df["year"] == year]
    row = rows["year"].notna()
    annual.append(
        {
            "year": year,
            "all_crash_rows": int(row.sum()),
            "crashes_with_known_factor": int(known.loc[rows.index].sum()),
            "road_rage_tagged_crashes": int(tagged.loc[rows.index].sum()),
            "road_rage_tagged_share_pct_of_known_factor_crashes": (
                100 * tagged.loc[rows.index].sum() / known.loc[rows.index].sum()
            ),
        }
    )
data = pd.DataFrame(annual)

option1 = data[["year", "road_rage_tagged_crashes", "all_crash_rows"]].rename(
    columns={"road_rage_tagged_crashes": "road_rage_tagged_crash_rows", "all_crash_rows": "all_crash_population_rows"}
)
option1.to_csv(OUT / "values_1.csv", index=False, float_format="%.4f")

option2 = data[["year", "road_rage_tagged_crashes", "crashes_with_known_factor", "road_rage_tagged_share_pct_of_known_factor_crashes"]].rename(
    columns={
        "road_rage_tagged_crashes": "road_rage_tagged_crash_rows",
        "crashes_with_known_factor": "known_factor_population_rows",
        "road_rage_tagged_share_pct_of_known_factor_crashes": "road_rage_tagged_share_percent",
    }
)
option2.to_csv(OUT / "values_2.csv", index=False, float_format="%.4f")

plt.style.use("seaborn-v0_8-whitegrid")

fig, ax = plt.subplots(figsize=(10.5, 5.8))
ax.plot(option1["year"], option1["road_rage_tagged_crash_rows"], color="#b43c36", marker="o", linewidth=2.5, markersize=6)
ax.set_title("NYC crashes tagged ‘Aggressive Driving/Road Rage’\nAnnual count among all police-reported crash rows", loc="left", fontsize=14, weight="bold", pad=15)
ax.set_xlabel("Crash year")
ax.set_ylabel("Tagged crash rows")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.text(0, -0.24, "Factor labels are police-reported; crashes with missing/unknown factors remain in the population and may be untagged.", transform=ax.transAxes, fontsize=9, color="#444444")
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10.5, 5.8))
ax.plot(option2["year"], option2["road_rage_tagged_share_percent"], color="#236b82", marker="o", linewidth=2.5, markersize=6)
ax.set_title("Share of NYC crashes with a known factor tagged\n‘Aggressive Driving/Road Rage’", loc="left", fontsize=14, weight="bold", pad=15)
ax.set_xlabel("Crash year")
ax.set_ylabel("Tagged crashes (% of crashes with ≥1 known factor)")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.text(0, -0.24, "Excludes crashes with no known contributing factor; factor completeness changed substantially over time.", transform=ax.transAxes, fontsize=9, color="#444444")
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print(data.to_string(index=False, formatters={"road_rage_tagged_share_pct_of_known_factor_crashes": "{:.4f}".format}))
