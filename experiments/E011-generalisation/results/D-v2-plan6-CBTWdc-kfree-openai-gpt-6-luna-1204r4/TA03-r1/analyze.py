from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
SOURCE = (ROOT / "data" / "crashes.parquet").as_posix().replace("'", "''")
FACTORS = [f'"contributing_factor_vehicle_{i}"' for i in range(1, 6)]
unsafe_condition = " OR ".join(f"{col} = 'Unsafe Speed'" for col in FACTORS)

con = duckdb.connect()
data = con.execute(
    f"""SELECT year(crash_date)::INTEGER AS year,
               count(*)::BIGINT AS all_crash_rows,
               count(*) FILTER (WHERE {unsafe_condition})::BIGINT AS unsafe_speed_crash_rows
        FROM read_parquet('{SOURCE}')
        WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
        GROUP BY year ORDER BY year"""
).fetchdf()
con.close()
data["pct_of_all_crash_rows"] = data["unsafe_speed_crash_rows"] / data["all_crash_rows"] * 100

for plan_id in (1, 2):
    data.to_csv(OUT / f"values_{plan_id}.csv", index=False, float_format="%.6f")

plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})
years = data["year"].astype(int)

fig, ax = plt.subplots(figsize=(11, 6.4))
ax.plot(years, data["unsafe_speed_crash_rows"], color="#b13b31", marker="o", linewidth=2.6, markersize=6)
ax.set_title("Crash rows with a recorded ‘Unsafe Speed’ factor", loc="left", fontsize=16, weight="bold", pad=30)
ax.text(0, 1.025, "NYC police-reported motor-vehicle crashes • 2013–2025 • each crash counted once",
        transform=ax.transAxes, fontsize=10, color="#454545")
ax.set_ylabel("Crash rows")
ax.set_xlabel("Calendar year")
ax.set_xticks(years)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", color="#dddddd", linewidth=0.8)
ax.annotate(f"{int(data.iloc[0]['unsafe_speed_crash_rows']):,}",
            (years.iloc[0], data.iloc[0]["unsafe_speed_crash_rows"]), xytext=(8, 9), textcoords="offset points", fontsize=9)
ax.annotate(f"{int(data.iloc[-1]['unsafe_speed_crash_rows']):,}",
            (years.iloc[-1], data.iloc[-1]["unsafe_speed_crash_rows"]), xytext=(-38, 9), textcoords="offset points", fontsize=9)
fig.text(0.125, 0.025,
         "Limitation: ‘Unsafe Speed’ is a reported contributing factor, not proof of causation; unknown factors may hide qualifying crashes.",
         fontsize=9, color="#454545")
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(11, 6.4))
ax.plot(years, data["pct_of_all_crash_rows"], color="#315f8c", marker="o", linewidth=2.6, markersize=6)
ax.set_title("Share of crash rows with a recorded ‘Unsafe Speed’ factor", loc="left", fontsize=16, weight="bold", pad=30)
ax.text(0, 1.025, "Among all NYC police-reported motor-vehicle crashes • 2013–2025 • each crash counted once",
        transform=ax.transAxes, fontsize=10, color="#454545")
ax.set_ylabel("Share of all crash rows (%)")
ax.set_xlabel("Calendar year")
ax.set_xticks(years)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", color="#dddddd", linewidth=0.8)
ax.annotate(f"{data.iloc[0]['pct_of_all_crash_rows']:.2f}%",
            (years.iloc[0], data.iloc[0]["pct_of_all_crash_rows"]), xytext=(8, 9), textcoords="offset points", fontsize=9)
ax.annotate(f"{data.iloc[-1]['pct_of_all_crash_rows']:.2f}%",
            (years.iloc[-1], data.iloc[-1]["pct_of_all_crash_rows"]), xytext=(-38, 9), textcoords="offset points", fontsize=9)
fig.text(0.125, 0.025,
         "Limitation: reported-factor share is not speeding prevalence; factor fields are often missing/‘Unspecified’ and recording varies over time.",
         fontsize=9, color="#454545")
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
