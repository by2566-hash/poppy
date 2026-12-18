import json
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
factor_cols = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
cols = ", ".join(["crash_date"] + factor_cols)
con = duckdb.connect()
data = con.execute(
    f"SELECT {cols} FROM read_parquet(?) WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'",
    [str(ROOT / "data/crashes.parquet")],
).fetchdf()
data["year"] = data["crash_date"].dt.year
alcohol = pd.Series(False, index=data.index)
for column in factor_cols:
    alcohol |= data[column].astype("string").str.strip().str.casefold().eq("alcohol involvement").fillna(False)
data["alcohol_related_recorded"] = alcohol
summary = data.groupby("year", as_index=False).agg(
    crash_rows=("crash_date", "size"),
    alcohol_related_crashes=("alcohol_related_recorded", "sum"),
)
summary["year"] = summary["year"].astype(int)
summary["alcohol_related_crashes"] = summary["alcohol_related_crashes"].astype(int)
summary["share_percent"] = summary["alcohol_related_crashes"] / summary["crash_rows"] * 100
summary.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")
summary.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

limitations = "Alcohol Involvement is a recorded contributing factor, not a measure of all alcohol-impaired driving or proof of causation; factor completeness/recording changes over time."
years = summary["year"]

fig, ax = plt.subplots(figsize=(11, 6.5))
ax.plot(years, summary["alcohol_related_crashes"], marker="o", color="#a83232", linewidth=2.4)
ax.set_title("Annual count of crashes with recorded Alcohol Involvement\nNYC police-reported crashes, complete calendar years 2013–2025", fontsize=14, pad=16)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crashes with Alcohol Involvement recorded")
ax.set_xticks(years)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.text(0.01, -0.24, "Limitation: police-reported contributing-factor data; unrecorded alcohol involvement is not counted. Partial 2012 and 2026 excluded.", transform=ax.transAxes, fontsize=9, wrap=True)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(11, 6.5))
ax.plot(years, summary["share_percent"], marker="o", color="#285f8f", linewidth=2.4)
ax.set_title("Share of NYC police-reported crashes with recorded Alcohol Involvement\nPercent of all police-reported crashes, complete calendar years 2013–2025", fontsize=14, pad=16)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crashes with Alcohol Involvement recorded (%)")
ax.set_xticks(years)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.text(0.01, -0.24, "Limitation: police-reported contributing-factor data; unrecorded alcohol involvement is not counted. Partial 2012 and 2026 excluded.", transform=ax.transAxes, fontsize=9, wrap=True)
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

for idx in (1, 2):
    plan_path = OUT / f"plan_{idx}.json"
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    plan["final_plan"]["analysis_code"] = "out/analyze.py"
    plan_path.write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
