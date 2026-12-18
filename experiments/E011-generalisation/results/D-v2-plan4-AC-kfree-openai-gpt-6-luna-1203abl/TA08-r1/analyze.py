from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
OUT.mkdir(exist_ok=True)
con = duckdb.connect()
con.execute("SET threads = 4")

SEASON = """
CASE
  WHEN EXTRACT(MONTH FROM crash_date) IN (12, 1, 2) THEN 'Winter'
  WHEN EXTRACT(MONTH FROM crash_date) IN (3, 4, 5) THEN 'Spring'
  WHEN EXTRACT(MONTH FROM crash_date) IN (6, 7, 8) THEN 'Summer'
  ELSE 'Fall'
END
"""
ORDER = "CASE season WHEN 'Winter' THEN 1 WHEN 'Spring' THEN 2 WHEN 'Summer' THEN 3 ELSE 4 END"
DATE_FILTER = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"

# Option 1: all police-reported crashes; no outcome columns are used.
crash_counts = con.execute(
    f"""
    SELECT {SEASON} AS season, COUNT(*)::BIGINT AS crashes
    FROM read_parquet(?)
    WHERE {DATE_FILTER}
    GROUP BY season
    ORDER BY {ORDER}
    """,
    [str(DATA)],
).df()
crash_counts.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(8.2, 5.3))
bars = ax.bar(crash_counts["season"], crash_counts["crashes"], color=["#517a9e", "#67a88b", "#e7a34b", "#9c7bb5"])
ax.bar_label(bars, labels=[f"{v:,.0f}" for v in crash_counts["crashes"]], padding=3, fontsize=9)
ax.set_ylabel("Police-reported crashes")
ax.set_title("Reported crash counts by meteorological season\nNYC motor vehicle crashes, 2013–2025", fontsize=13, pad=14)
ax.text(0.5, 1.005, "Unadjusted counts; traffic exposure is unavailable. Partial 2012 and 2026 are excluded.", transform=ax.transAxes, ha="center", va="bottom", fontsize=8.5, color="#444444")
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", alpha=0.2)
fig.tight_layout(rect=(0, 0, 1, 0.95))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

# Options 2 and 3 use only records with both person outcome fields reported.
complete_filter = f"{DATE_FILTER} AND number_of_persons_injured IS NOT NULL AND number_of_persons_killed IS NOT NULL"

# Option 2: aggregate people injured and killed separately, then display their sum as stacked bars.
harm_counts = con.execute(
    f"""
    SELECT {SEASON} AS season,
           SUM(number_of_persons_injured)::BIGINT AS persons_injured,
           SUM(number_of_persons_killed)::BIGINT AS persons_killed
    FROM read_parquet(?)
    WHERE {complete_filter}
    GROUP BY season
    ORDER BY {ORDER}
    """,
    [str(DATA)],
).df()
harm_counts["persons_harmed_total"] = harm_counts["persons_injured"] + harm_counts["persons_killed"]
harm_counts.to_csv(OUT / "values_2.csv", index=False)

fig, ax = plt.subplots(figsize=(8.2, 5.3))
ax.bar(harm_counts["season"], harm_counts["persons_injured"], label="Injured", color="#e7a34b")
bars = ax.bar(harm_counts["season"], harm_counts["persons_killed"], bottom=harm_counts["persons_injured"], label="Killed", color="#8f3f45")
for i, total in enumerate(harm_counts["persons_harmed_total"]):
    ax.text(i, total + harm_counts["persons_harmed_total"].max() * 0.008, f"{total:,.0f}", ha="center", va="bottom", fontsize=9)
ax.set_ylabel("Reported people injured or killed")
ax.set_title("Reported injured and killed people by meteorological season\nNYC motor vehicle crashes, 2013–2025", fontsize=13, pad=14)
ax.text(0.5, 1.005, "Complete person-outcome records only; 42 crashes excluded. No traffic-exposure denominator.", transform=ax.transAxes, ha="center", va="bottom", fontsize=8.5, color="#444444")
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", alpha=0.2)
fig.tight_layout(rect=(0, 0, 1, 0.95))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

# Option 3: fraction of complete-outcome crash records with any reported injury or death.
harm_share = con.execute(
    f"""
    SELECT {SEASON} AS season,
           COUNT(*)::BIGINT AS eligible_crashes,
           COUNT(*) FILTER (
             WHERE number_of_persons_injured > 0 OR number_of_persons_killed > 0
           )::BIGINT AS crashes_with_harm
    FROM read_parquet(?)
    WHERE {complete_filter}
    GROUP BY season
    ORDER BY {ORDER}
    """,
    [str(DATA)],
).df()
harm_share["share_with_harm"] = harm_share["crashes_with_harm"] / harm_share["eligible_crashes"]
harm_share["percent_with_harm"] = 100 * harm_share["share_with_harm"]
harm_share.to_csv(OUT / "values_3.csv", index=False)

fig, ax = plt.subplots(figsize=(8.2, 5.3))
bars = ax.bar(harm_share["season"], harm_share["percent_with_harm"], color=["#517a9e", "#67a88b", "#e7a34b", "#9c7bb5"])
ax.bar_label(bars, labels=[f"{v:.2f}%" for v in harm_share["percent_with_harm"]], padding=3, fontsize=9)
ax.set_ylabel("Share of eligible crashes with any reported injury or death")
ax.set_ylim(0, max(harm_share["percent_with_harm"]) * 1.18)
ax.set_title("Share of crashes with any reported injury or death\nby meteorological season, NYC, 2013–2025", fontsize=13, pad=14)
ax.text(0.5, 1.005, "Not exposure-adjusted; complete outcome records only (42 crashes excluded). Partial 2012 and 2026 are excluded.", transform=ax.transAxes, ha="center", va="bottom", fontsize=8.5, color="#444444")
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", alpha=0.2)
fig.tight_layout(rect=(0, 0, 1, 0.95))
fig.savefig(OUT / "option_3.png", dpi=180, bbox_inches="tight")
plt.close(fig)
