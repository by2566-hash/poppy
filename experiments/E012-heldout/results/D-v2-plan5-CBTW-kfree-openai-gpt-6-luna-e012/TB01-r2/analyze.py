from pathlib import Path
import re

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(".")
OUT = ROOT / "out"
YEARS = list(range(2013, 2026))
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = {"", "unknown", "unspecified", "unk", "n/a", "n.a.", "na", "none", "null", "not known", "not reported", "not applicable", "not available", "no data", "no information", "?"}

con = duckdb.connect()
df = con.execute(
    "SELECT crash_date, " + ", ".join(TYPE_COLS) + " FROM read_parquet('data/crashes.parquet')"
).fetchdf()
df["crash_date"] = pd.to_datetime(df["crash_date"], errors="coerce")
df["year"] = df["crash_date"].dt.year
for col in TYPE_COLS:
    df[col] = df[col].map(lambda x: None if x is None or pd.isna(x) else str(x).strip())
df = df[df["year"].isin(YEARS)].copy()


def is_known(value):
    return value is not None and value.lower() not in UNKNOWN and re.fullmatch(r"[+-]?\d+(?:\.\d+)?", value) is None


df["bus_involved"] = df[TYPE_COLS].apply(
    lambda row: any(value is not None and "bus" in value.lower() for value in row), axis=1
)
df["known_type"] = df[TYPE_COLS].apply(lambda row: any(is_known(value) for value in row), axis=1)
df["all_types_unknown"] = ~df["known_type"]

rows = []
for year in YEARS:
    annual = df[df["year"] == year]
    known = annual[annual["known_type"]]
    buses = int(annual["bus_involved"].sum())
    unknown = int(annual["all_types_unknown"].sum())
    all_crashes = int(len(annual))
    known_crashes = int(len(known))
    bus_known = int(known["bus_involved"].sum())
    rows.append(
        {
            "year": year,
            "all_police_reported_crashes": all_crashes,
            "crashes_with_bus_label": buses,
            "crashes_all_five_vehicle_types_missing_unknown_or_impossible": unknown,
            "crashes_with_known_vehicle_type": known_crashes,
            "known_type_crashes_with_bus_label": bus_known,
            "bus_share_of_known_type_crashes_percent": 100 * bus_known / known_crashes,
        }
    )
values = pd.DataFrame(rows)
values.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")
values.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

plt.style.use("seaborn-v0_8-whitegrid")

fig, ax = plt.subplots(figsize=(12, 6.5))
ax.plot(values["year"], values["crashes_with_bus_label"], marker="o", linewidth=2.5,
        color="#176B87", label="At least one bus-labeled vehicle")
ax.plot(values["year"], values["crashes_all_five_vehicle_types_missing_unknown_or_impossible"], marker="s",
        linewidth=1.8, linestyle="--", color="#8B9298", label="All five vehicle types unclassifiable")
fig.suptitle("Annual count of NYC police-reported crashes involving a bus-labeled vehicle (2013–2025)",
             fontsize=15, x=0.08, y=0.98, ha="left")
fig.text(0.08, 0.925, "Complete calendar years; not a bus risk rate. Wholly unclassifiable vehicle-type rows are shown separately.",
         fontsize=10, color="#555555", ha="left")
ax.set_xlabel("Crash year")
ax.set_ylabel("Crashes (one row per crash)")
ax.set_xticks(YEARS)
ax.set_ylim(bottom=0)
ax.tick_params(axis="x", rotation=45)
ax.legend(frameon=False, loc="upper right")
fig.subplots_adjust(top=0.86, bottom=0.16, left=0.08, right=0.98)
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(12, 6.5))
ax.plot(values["year"], values["bus_share_of_known_type_crashes_percent"], marker="o",
        linewidth=2.5, color="#B45525")
fig.suptitle("Share of classifiable NYC police-reported crashes involving a bus-labeled vehicle (2013–2025)",
             fontsize=15, x=0.08, y=0.98, ha="left")
fig.text(0.08, 0.925, "Denominator excludes crashes with all five vehicle types missing/unknown/invalid; not an exposure-adjusted bus risk rate.",
         fontsize=10, color="#555555", ha="left")
ax.set_xlabel("Crash year")
ax.set_ylabel("Share of crashes with known vehicle type (%)")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
fig.subplots_adjust(top=0.86, bottom=0.16, left=0.08, right=0.98)
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
