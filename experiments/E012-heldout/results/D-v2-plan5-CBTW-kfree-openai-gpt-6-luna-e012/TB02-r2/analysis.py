from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
TARGET = "Aggressive Driving/Road Rage"

con = duckdb.connect()
factor_sql = ", ".join(f'"{column}"' for column in FACTORS)
df = con.execute(
    f"SELECT crash_date, {factor_sql} FROM read_parquet(?) "
    "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'",
    [str(DATA)],
).fetchdf()
df["year"] = df["crash_date"].dt.year
tagged = pd.Series(False, index=df.index)
for column in FACTORS:
    tagged |= df[column].eq(TARGET).fillna(False)
df["tagged"] = tagged

annual = (
    df.groupby("year", as_index=False)
    .agg(total_crash_rows=("crash_date", "size"), tagged_crash_rows=("tagged", "sum"))
    .sort_values("year")
)
annual["share_percent"] = 100 * annual["tagged_crash_rows"] / annual["total_crash_rows"]
annual.to_csv(ROOT / "values_1.csv", index=False)
annual.to_csv(ROOT / "values_2.csv", index=False)

plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})

fig, ax = plt.subplots(figsize=(10.5, 6.2))
bars = ax.bar(annual["year"], annual["tagged_crash_rows"], color="#d1495b", width=0.72)
ax.set_title("Annual crash count tagged ‘Aggressive Driving/Road Rage’\nNYC police-reported motor vehicle crashes, 2013–2025", loc="left", fontsize=15, weight="bold", pad=17)
ax.set_ylabel("Distinct crash rows with the exact factor label")
ax.set_xlabel("Crash year")
ax.set_xticks(annual["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.22)
ax.set_axisbelow(True)
ax.text(0, -0.24, "Limitation: this is a recorded contributing-factor label, not a validated count of road-rage events; factor recording changed over time.", transform=ax.transAxes, fontsize=9, color="#444444")
for bar, value in zip(bars, annual["tagged_crash_rows"]):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 10, f"{int(value):,}", ha="center", va="bottom", fontsize=8)
fig.tight_layout()
fig.savefig(ROOT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10.5, 6.2))
ax.plot(annual["year"], annual["share_percent"], color="#2878a5", marker="o", linewidth=2.5, markersize=6)
ax.set_title("Share of NYC crash records tagged ‘Aggressive Driving/Road Rage’\nAll police-reported motor vehicle crashes, 2013–2025", loc="left", fontsize=15, weight="bold", pad=17)
ax.set_ylabel("Crash rows with exact factor label (% of all crash rows)")
ax.set_xlabel("Crash year")
ax.set_xticks(annual["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.22)
ax.set_axisbelow(True)
ax.text(0, -0.24, "Limitation: factor fields are often unspecified or malformed; this share tracks recorded labels, not all road rage.", transform=ax.transAxes, fontsize=9, color="#444444")
for year, value in zip(annual["year"], annual["share_percent"]):
    ax.annotate(f"{value:.2f}%", (year, value), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=8)
fig.tight_layout()
fig.savefig(ROOT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print(annual.to_string(index=False, formatters={"share_percent": "{:.4f}".format}))
