from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
YEARS = list(range(2013, 2026))
VEHICLE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
PRIVATE_CAR_CODES = {
    "SEDAN",
    "2 DR SEDAN",
    "4 DR SEDAN",
    "STATION WAGON/SPORT UTILITY VEHICLE",
    "SPORT UTILITY / STATION WAGON",
    "PASSENGER VEHICLE",
    "PASSENGER",
    "CAR",
    "CAR/SUV",
}

columns = ["crash_date", *VEHICLE_COLS, "number_of_persons_injured", "number_of_persons_killed"]
quoted_columns = ", ".join(f'"{column}"' for column in columns)
df = duckdb.connect().execute(
    f"SELECT {quoted_columns} FROM read_parquet(?) "
    "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'",
    [str(ROOT / "data" / "crashes.parquet")],
).fetchdf()
df["crash_date"] = pd.to_datetime(df["crash_date"])
df["year"] = df["crash_date"].dt.year

normalized = pd.DataFrame(
    {column: df[column].astype("string").str.strip().str.upper() for column in VEHICLE_COLS}
)
taxi_rows = normalized.eq("TAXI").any(axis=1)
private_car_rows = normalized.isin(PRIVATE_CAR_CODES).any(axis=1)


def plot_style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#d9dfe5", linewidth=0.7, alpha=0.8)
    ax.set_axisbelow(True)


# Option 1: crash involvement counts (not an exposure-adjusted safety rate).
series = [("Taxi-involved", taxi_rows), ("Private-car-involved", private_car_rows)]
counts = []
for label, mask in series:
    for year in YEARS:
        counts.append({"year": year, "group": label, "crashes": int((mask & df["year"].eq(year)).sum())})
values_1 = pd.DataFrame(counts)
values_1.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(10.5, 5.7), constrained_layout=True)
colors = {"Taxi-involved": "#007c91", "Private-car-involved": "#c45a23"}
for label in ("Private-car-involved", "Taxi-involved"):
    subset = values_1[values_1["group"].eq(label)]
    ax.plot(subset["year"], subset["crashes"], marker="o", markersize=4, linewidth=2.2, color=colors[label], label=label)
ax.set_yscale("log")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.set_ylabel("Distinct crash rows (log scale)")
ax.set_xlabel("Calendar year")
ax.set_title("Annual count of NYC police-reported crashes involving listed taxi or private-car codes", loc="left", weight="bold", pad=23)
ax.text(
    0,
    1.02,
    "2013–2025 · crashes can appear in both groups · counts are not per-trip safety rates",
    transform=ax.transAxes,
    fontsize=9,
    color="#4b5563",
)
ax.legend(frameon=False, loc="best")
plot_style(ax)
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

# Option 2: share of outcome-complete crashes with any crash-wide injury/death.
injured = pd.to_numeric(df["number_of_persons_injured"], errors="coerce")
killed = pd.to_numeric(df["number_of_persons_killed"], errors="coerce")
outcome_complete = injured.notna() & killed.notna()
any_injury_or_death = (injured.gt(0) | killed.gt(0)) & outcome_complete

shares = []
for label, mask in series:
    for year in YEARS:
        in_year = df["year"].eq(year)
        denominator_mask = mask & in_year & outcome_complete
        denominator = int(denominator_mask.sum())
        numerator = int((denominator_mask & any_injury_or_death).sum())
        shares.append(
            {
                "year": year,
                "group": label,
                "injury_or_death_crashes": numerator,
                "eligible_crashes": denominator,
                "share_pct": 100 * numerator / denominator if denominator else float("nan"),
            }
        )
values_2 = pd.DataFrame(shares)
values_2.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

fig, ax = plt.subplots(figsize=(10.5, 5.7), constrained_layout=True)
for label in ("Private-car-involved", "Taxi-involved"):
    subset = values_2[values_2["group"].eq(label)]
    ax.plot(subset["year"], subset["share_pct"], marker="o", markersize=4, linewidth=2.2, color=colors[label], label=label)
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.set_ylabel("Crashes with ≥1 person injured or killed (%)")
ax.set_xlabel("Calendar year")
ax.set_title("NYC police-reported crash-level injury/death share for listed taxi or private-car codes", loc="left", weight="bold", pad=23)
ax.text(
    0,
    1.02,
    "2013–2025 · crash-wide outcomes, not vehicle-specific · no trip or mileage exposure",
    transform=ax.transAxes,
    fontsize=9,
    color="#4b5563",
)
ax.legend(frameon=False, loc="best")
plot_style(ax)
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print("Option 1 endpoint counts:")
print(values_1[values_1["year"].isin([2013, 2025])].to_string(index=False))
print("Option 2 endpoint shares:")
print(values_2[values_2["year"].isin([2013, 2025])].to_string(index=False))
