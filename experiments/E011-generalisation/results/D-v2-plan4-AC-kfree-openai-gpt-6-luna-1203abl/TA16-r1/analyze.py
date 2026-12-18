from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
FACTOR_COLUMNS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
quoted_columns = ", ".join(['"crash_date"', *(f'"{col}"' for col in FACTOR_COLUMNS)])
crashes = duckdb.connect().execute(
    f"SELECT {quoted_columns} FROM read_parquet(?)",
    [str(ROOT / "data" / "crashes.parquet")],
).df()
crashes["crash_date"] = pd.to_datetime(crashes["crash_date"], errors="coerce")
crashes = crashes.loc[crashes["crash_date"].dt.year.between(2013, 2025)].copy()
crashes["year"] = crashes["crash_date"].dt.year

alcohol_recorded = pd.Series(False, index=crashes.index)
for col in FACTOR_COLUMNS:
    alcohol_recorded |= (
        crashes[col].astype("string").str.strip().str.casefold().eq("alcohol involvement").fillna(False)
    )
crashes["alcohol_recorded"] = alcohol_recorded

values = (
    crashes.groupby("year", as_index=False)
    .agg(
        alcohol_recorded_crashes=("alcohol_recorded", "sum"),
        total_crashes=("alcohol_recorded", "size"),
    )
    .rename(columns={"year": "calendar_year"})
)
values["alcohol_recorded_share_percent"] = (
    values["alcohol_recorded_crashes"] / values["total_crashes"] * 100
)
values.to_csv(OUT / "values_1.csv", index=False)
values.to_csv(OUT / "values_2.csv", index=False)

limitation = (
    "Recorded Alcohol Involvement labels only; 32.6% of full-year crashes have all five factor fields missing/unknown. "
    "2012 and 2026 partial years excluded."
)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(values["calendar_year"], values["alcohol_recorded_crashes"], marker="o", linewidth=2.2, color="#176B87")
ax.set_title("Annual count of crashes with recorded Alcohol Involvement\nNYC police-reported motor vehicle crashes, complete years 2013–2025", pad=14)
ax.set_xlabel("Calendar year of crash")
ax.set_ylabel("Crashes with Alcohol Involvement recorded")
ax.set_xticks(values["calendar_year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.5, 0.015, limitation, ha="center", fontsize=9, wrap=True)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(values["calendar_year"], values["alcohol_recorded_share_percent"], marker="o", linewidth=2.2, color="#A64B2A")
ax.set_title("Annual share of crashes with recorded Alcohol Involvement\nNYC police-reported motor vehicle crashes, complete years 2013–2025", pad=14)
ax.set_xlabel("Calendar year of crash")
ax.set_ylabel("Crashes with Alcohol Involvement recorded (%)")
ax.set_xticks(values["calendar_year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.5, 0.015, limitation, ha="center", fontsize=9, wrap=True)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
