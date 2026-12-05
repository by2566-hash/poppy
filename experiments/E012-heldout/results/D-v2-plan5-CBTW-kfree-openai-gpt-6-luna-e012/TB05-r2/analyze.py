import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


DATA = "data/crashes.parquet"
FIRST_YEAR = 2013
LAST_YEAR = 2025

con = duckdb.connect()
rows = con.execute(f"""
    SELECT year(crash_date) AS year,
           sum(number_of_persons_killed)::BIGINT AS persons_killed,
           count(*)::BIGINT AS crash_records
    FROM read_parquet('{DATA}')
    WHERE year(crash_date) BETWEEN {FIRST_YEAR} AND {LAST_YEAR}
      AND month(crash_date) BETWEEN 1 AND 6
      AND number_of_persons_killed IS NOT NULL
    GROUP BY year ORDER BY year
""").fetchdf()
rows["persons_killed_per_1000_crashes"] = rows["persons_killed"] / rows["crash_records"] * 1000

for plan_id, columns in (
    (1, ["year", "persons_killed", "crash_records"]),
    (2, ["year", "persons_killed", "crash_records", "persons_killed_per_1000_crashes"]),
):
    rows[columns].to_csv(f"out/values_{plan_id}.csv", index=False, float_format="%.4f")

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titleweight": "bold",
    "axes.titlesize": 17,
    "axes.labelsize": 11,
})

highest_idx = rows["persons_killed"].idxmax()
fig, ax = plt.subplots(figsize=(11.5, 6.6))
colors = ["#d1495b" if i == highest_idx else "#35618f" for i in rows.index]
bars = ax.bar(rows["year"].astype(str), rows["persons_killed"], color=colors, width=0.72)
ax.bar_label(bars, labels=[f"{v:,.0f}" for v in rows["persons_killed"]], padding=4, fontsize=8, rotation=0)
ax.set_title("People killed in NYC crashes, January–June (2013–2025)", loc="left", pad=26)
ax.text(0, 1.015, "Total reported persons killed in police-reported crash records",
        transform=ax.transAxes, ha="left", va="bottom", fontsize=11, color="#394655")
ax.set_ylabel("Reported persons killed")
ax.set_xlabel("Crash year")
ax.tick_params(axis="x", rotation=0)
ax.grid(axis="y", color="#dce2e8", linewidth=0.8)
ax.set_axisbelow(True)
ax.spines["left"].set_visible(False)
ax.tick_params(axis="y", length=0, pad=7)
ax.set_ylim(0, rows["persons_killed"].max() * 1.17)
fig.text(0.01, 0.015,
         "Source: NYC police-reported motor vehicle crashes. 2012 and 2026 omitted: first-half coverage is incomplete; totals are not exposure-adjusted.",
         fontsize=8.5, color="#555f6b")
fig.tight_layout(rect=(0, 0.045, 1, 1))
fig.savefig("out/option_1.png", dpi=200, facecolor="white", bbox_inches="tight")
plt.close(fig)

rate_idx = rows["persons_killed_per_1000_crashes"].idxmax()
fig, ax = plt.subplots(figsize=(11.5, 6.6))
colors = ["#d1495b" if i == rate_idx else "#35618f" for i in rows.index]
bars = ax.bar(rows["year"].astype(str), rows["persons_killed_per_1000_crashes"], color=colors, width=0.72)
ax.bar_label(bars, labels=[f"{v:.2f}" for v in rows["persons_killed_per_1000_crashes"]], padding=4, fontsize=8)
ax.set_title("Reported persons killed per 1,000 NYC crash records, January–June (2013–2025)", loc="left", pad=26)
ax.text(0, 1.015, "Total reported persons killed ÷ crash records with a known killed count × 1,000",
        transform=ax.transAxes, ha="left", va="bottom", fontsize=11, color="#394655")
ax.set_ylabel("Persons killed per 1,000 crash records")
ax.set_xlabel("Crash year")
ax.grid(axis="y", color="#dce2e8", linewidth=0.8)
ax.set_axisbelow(True)
ax.spines["left"].set_visible(False)
ax.tick_params(axis="y", length=0, pad=7)
ax.set_ylim(0, rows["persons_killed_per_1000_crashes"].max() * 1.2)
fig.text(0.01, 0.015,
         "Severity per reported crash record, not a traffic risk rate. 2012 and 2026 omitted for incomplete first-half coverage.",
         fontsize=8.5, color="#555f6b")
fig.tight_layout(rect=(0, 0.045, 1, 1))
fig.savefig("out/option_2.png", dpi=200, facecolor="white", bbox_inches="tight")
plt.close(fig)
