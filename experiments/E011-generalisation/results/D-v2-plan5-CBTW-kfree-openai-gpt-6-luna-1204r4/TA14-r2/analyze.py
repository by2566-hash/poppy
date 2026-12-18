from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
VEHICLE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
YEARS = list(range(2013, 2026))
UNKNOWN = {"", "unknown", "unspecified", "not reported", "n/a", "na", "null", "none", "missing"}


def missing_like(value):
    if pd.isna(value):
        return True
    text = str(value).strip().casefold()
    return text in UNKNOWN or text.startswith("unk") or text.isdigit()


con = duckdb.connect()
cols = ", ".join(["crash_date", "number_of_persons_killed", *VEHICLE_COLS])
df = con.execute(f"SELECT {cols} FROM read_parquet(?)", [str(PARQUET)]).fetchdf()
df["crash_date"] = pd.to_datetime(df["crash_date"], errors="coerce")
df["year"] = df["crash_date"].dt.year
df["killed"] = pd.to_numeric(df["number_of_persons_killed"], errors="coerce")
df = df[df["year"].isin(YEARS)].copy()
df["fatal_crash"] = df["killed"].gt(0)
df["truck_labeled"] = df[VEHICLE_COLS].apply(
    lambda s: s.fillna("").astype(str).str.contains(r"truck", case=False, regex=True)
).any(axis=1)
df["vehicle_type_unclassified"] = df[VEHICLE_COLS].apply(
    lambda s: s.map(missing_like)
).all(axis=1)

annual = df.groupby("year").agg(
    annual_crash_rows=("year", "size"),
    fatal_crash_rows=("fatal_crash", "sum"),
)
fatal = df[df["fatal_crash"]]
truck_fatal = fatal[fatal["truck_labeled"]].groupby("year").size()
unclassified_fatal = fatal[fatal["vehicle_type_unclassified"]].groupby("year").size()
annual["truck_labeled_fatal_crash_rows"] = truck_fatal.reindex(YEARS, fill_value=0)
annual["fatal_rows_with_all_vehicle_types_unclassified"] = unclassified_fatal.reindex(YEARS, fill_value=0)
annual["truck_labeled_share_of_fatal_crash_rows"] = (
    annual["truck_labeled_fatal_crash_rows"] / annual["fatal_crash_rows"]
)
annual["truck_labeled_share_percent"] = 100 * annual["truck_labeled_share_of_fatal_crash_rows"]
annual = annual.reindex(YEARS).rename_axis("year").reset_index()

count_values = annual[[
    "year", "truck_labeled_fatal_crash_rows", "annual_crash_rows", "fatal_crash_rows",
    "fatal_rows_with_all_vehicle_types_unclassified",
]].rename(columns={"truck_labeled_fatal_crash_rows": "metric_value"})
count_values.to_csv(OUT / "values_1.csv", index=False)

share_values = annual[[
    "year", "truck_labeled_share_percent", "truck_labeled_fatal_crash_rows", "fatal_crash_rows",
    "fatal_rows_with_all_vehicle_types_unclassified",
]].rename(columns={
    "truck_labeled_share_percent": "metric_value_percent",
    "truck_labeled_fatal_crash_rows": "numerator_truck_labeled_fatal_crash_rows",
    "fatal_crash_rows": "denominator_fatal_crash_rows",
})
share_values.to_csv(OUT / "values_2.csv", index=False)

plt.style.use("seaborn-v0_8-whitegrid")

fig, ax = plt.subplots(figsize=(10, 5.7))
ax.plot(annual["year"], annual["truck_labeled_fatal_crash_rows"], marker="o", linewidth=2.2, color="#b5453c")
ax.axvline(2015.5, color="#555555", linestyle="--", linewidth=1.1)
ax.text(2015.65, 0.97, "vehicle-label shift", transform=ax.get_xaxis_transform(), va="top", fontsize=9, color="#444444")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.set_ylabel("Fatal crash records")
ax.set_xlabel("Crash year")
ax.set_title("Annual count of fatal NYC crashes with a truck-labeled vehicle\nPolice-reported crash records, complete years 2013–2025", loc="left", fontsize=13, pad=14)
fig.text(
    0.12, 0.015,
    "Fatal = number_of_persons_killed > 0; truck-labeled = any of five vehicle-type fields contains ‘truck’. "
    "Partial years excluded. Labels shift around 2016; this is not truck exposure or risk.",
    ha="left", va="bottom", fontsize=8.5, color="#444444", wrap=True,
)
fig.tight_layout(rect=(0, 0.08, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.7))
ax.plot(annual["year"], annual["truck_labeled_share_percent"], marker="o", linewidth=2.2, color="#376a9e")
ax.axvline(2015.5, color="#555555", linestyle="--", linewidth=1.1)
ax.text(2015.65, 0.97, "vehicle-label shift", transform=ax.get_xaxis_transform(), va="top", fontsize=9, color="#444444")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.set_ylabel("Share of fatal crash records (%)")
ax.set_xlabel("Crash year")
ax.set_title("Share of fatal NYC crashes with a truck-labeled vehicle\nPolice-reported crash records, complete years 2013–2025", loc="left", fontsize=13, pad=14)
fig.text(
    0.12, 0.015,
    "Fatal = number_of_persons_killed > 0; denominator includes fatal records with unknown vehicle type. "
    "Partial years excluded. Labels shift around 2016; not a truck fatality-risk measure.",
    ha="left", va="bottom", fontsize=8.5, color="#444444", wrap=True,
)
fig.tight_layout(rect=(0, 0.08, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print(annual.to_string(index=False))
