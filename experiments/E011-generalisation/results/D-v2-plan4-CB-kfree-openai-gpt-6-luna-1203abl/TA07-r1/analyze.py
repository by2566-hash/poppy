from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
YEARS = (2013, 2025)

con = duckdb.connect()
con.execute("SET TimeZone='UTC'")
query = """
    SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
           COUNT(*)::BIGINT AS crash_rows,
           SUM(number_of_persons_injured)::BIGINT AS persons_injured,
           SUM(number_of_persons_killed)::BIGINT AS persons_killed,
           SUM(number_of_persons_injured + number_of_persons_killed)::BIGINT AS persons_harmed,
           COUNT(*) FILTER (
               WHERE number_of_persons_injured > 0 OR number_of_persons_killed > 0
           )::BIGINT AS crashes_with_harm
    FROM read_parquet(?)
    WHERE EXTRACT(YEAR FROM crash_date) BETWEEN ? AND ?
      AND ISODOW(crash_date) BETWEEN 1 AND 5
      AND ((crash_time >= TIME '07:00:00' AND crash_time < TIME '10:00:00')
        OR (crash_time >= TIME '16:00:00' AND crash_time < TIME '19:00:00'))
      AND number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
    GROUP BY year ORDER BY year
"""
df = con.execute(query, [str(DATA), *YEARS]).df()
expected_years = list(range(YEARS[0], YEARS[1] + 1))
if df["year"].tolist() != expected_years:
    raise ValueError(f"Unexpected year coverage: {df['year'].tolist()}")
df["percent_crashes_with_harm"] = df["crashes_with_harm"] / df["crash_rows"] * 100

out1 = df[["year", "crash_rows", "persons_injured", "persons_killed", "persons_harmed"]]
out1.to_csv(OUT / "values_1.csv", index=False)
out2 = df[["year", "crashes_with_harm", "crash_rows", "percent_crashes_with_harm"]]
out2.to_csv(OUT / "values_2.csv", index=False, float_format="%.4f")

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titleweight": "bold",
})

fig, ax = plt.subplots(figsize=(11, 6.2), constrained_layout=True)
ax.bar(df["year"], df["persons_harmed"], color="#176B87", width=0.72)
ax.set_title("Reported people injured or killed in NYC weekday rush-hour crashes", loc="left", fontsize=16, pad=18)
ax.text(0, 1.015, "Annual total · Monday–Friday, 07:00–09:59 and 16:00–18:59 · 2013–2025",
        transform=ax.transAxes, fontsize=10, color="#444444", va="bottom")
ax.set_ylabel("People injured + people killed (reported count)")
ax.set_xlabel("Crash year")
ax.set_xticks(df["year"])
ax.tick_params(axis="x", labelrotation=45)
ax.grid(axis="y", color="#D9E0E3", linewidth=0.8)
ax.set_axisbelow(True)
ax.text(0, -0.24,
        "Police-reported harm, not risk per trip or traffic volume. Excludes partial 2012/2026 and 11 rush-hour rows with incomplete injury/death fields.",
        transform=ax.transAxes, fontsize=9, color="#555555", va="top")
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight", facecolor="white")
plt.close(fig)

fig, ax = plt.subplots(figsize=(11, 6.2), constrained_layout=True)
ax.plot(df["year"], df["percent_crashes_with_harm"], color="#C4472D", linewidth=2.7,
        marker="o", markersize=5.5)
ax.set_title("Share of NYC weekday rush-hour crashes with an injury or death", loc="left", fontsize=16, pad=18)
ax.text(0, 1.015, "Annual percentage of qualifying crashes · Monday–Friday, 07:00–09:59 and 16:00–18:59 · 2013–2025",
        transform=ax.transAxes, fontsize=10, color="#444444", va="bottom")
ax.set_ylabel("Crashes with ≥1 person injured or killed (%)")
ax.set_ylim(0, 50)
ax.set_xlabel("Crash year")
ax.set_xticks(df["year"])
ax.tick_params(axis="x", labelrotation=45)
ax.grid(axis="y", color="#E6DDDA", linewidth=0.8)
ax.set_axisbelow(True)
ax.text(0, -0.24,
        "Severity among police-reported crashes, not risk per trip or traffic volume. Excludes partial 2012/2026 and 11 crashes with incomplete injury/death fields.",
        transform=ax.transAxes, fontsize=9, color="#555555", va="top")
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight", facecolor="white")
plt.close(fig)
