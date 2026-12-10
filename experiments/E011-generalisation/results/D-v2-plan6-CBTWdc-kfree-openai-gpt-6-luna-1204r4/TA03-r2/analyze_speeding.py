from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "crashes.parquet"
fields = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
unsafe_expr = " OR ".join(
    f"lower(trim(coalesce(CAST({field} AS VARCHAR), ''))) = 'unsafe speed'"
    for field in fields
)

con = duckdb.connect()
data_path = str(DATA).replace("'", "''")
query = f"""
    SELECT year(crash_date) AS year,
           count(*) AS crash_rows,
           count(*) FILTER (WHERE {unsafe_expr}) AS unsafe_speed_crashes,
           min(crash_date) AS first_date,
           max(crash_date) AS last_date
    FROM read_parquet('{data_path}')
    WHERE crash_date >= DATE '2013-01-01'
    GROUP BY year
    ORDER BY year
"""
df = con.execute(query).df()
con.close()
df["unsafe_speed_share"] = df["unsafe_speed_crashes"] / df["crash_rows"]
df["period_coverage"] = df.apply(
    lambda row: f"{row['first_date']} through {row['last_date']}", axis=1
)

columns = ["year", "crash_rows", "unsafe_speed_crashes", "unsafe_speed_share", "first_date", "last_date", "period_coverage"]
for option_id in (1, 2):
    df[columns].to_csv(OUT / f"values_{option_id}.csv", index=False)

plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
full = df[df["year"] < 2026]
partial = df[df["year"] == 2026]

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(full["year"], full["unsafe_speed_crashes"], color="#176B87", marker="o", linewidth=2.3, markersize=5)
if not partial.empty:
    ax.scatter(partial["year"], partial["unsafe_speed_crashes"], facecolors="white", edgecolors="#176B87", s=75, linewidths=2, zorder=3)
    ax.annotate("2026 partial", (partial["year"].iloc[0], partial["unsafe_speed_crashes"].iloc[0]), xytext=(-8, 10), textcoords="offset points", ha="right", fontsize=9)
ax.set_title("Annual count of NYC crash reports marked ‘Unsafe Speed’\nPolice-reported motor vehicle crashes; 2026 is partial", loc="left", fontsize=14, weight="bold", pad=18)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash reports (one count per crash with any matching factor)")
ax.set_xticks(df["year"].astype(int))
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", color="#d9e1e5", linewidth=0.8)
fig.text(0.01, 0.01, "Source: NYC crash records. ‘Unsafe Speed’ is an attributed contributing-factor label, not a measure of all speeding; reporting completeness changed markedly around 2015–2016.", fontsize=8.5, color="#444444")
fig.tight_layout(rect=[0, 0.07, 1, 1])
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(full["year"], full["unsafe_speed_share"] * 100, color="#A64B2A", marker="o", linewidth=2.3, markersize=5)
if not partial.empty:
    ax.scatter(partial["year"], partial["unsafe_speed_share"] * 100, facecolors="white", edgecolors="#A64B2A", s=75, linewidths=2, zorder=3)
    ax.annotate("2026 partial", (partial["year"].iloc[0], partial["unsafe_speed_share"].iloc[0] * 100), xytext=(-8, 10), textcoords="offset points", ha="right", fontsize=9)
ax.set_title("Share of NYC crash reports marked ‘Unsafe Speed’\nAll police-reported motor vehicle crashes in each year; 2026 is partial", loc="left", fontsize=14, weight="bold", pad=18)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash reports marked Unsafe Speed (%)")
ax.set_xticks(df["year"].astype(int))
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", color="#d9e1e5", linewidth=0.8)
fig.text(0.01, 0.01, "Source: NYC crash records. Numerator counts each crash once if any of five contributing-factor fields says ‘Unsafe Speed’; this is not a measure of all speeding, and reporting completeness changed markedly around 2015–2016.", fontsize=8.5, color="#444444")
fig.tight_layout(rect=[0, 0.07, 1, 1])
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
