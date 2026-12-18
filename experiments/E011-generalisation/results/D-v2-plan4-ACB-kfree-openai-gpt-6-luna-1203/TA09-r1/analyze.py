from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
SOURCE = (ROOT / "data" / "crashes.parquet").as_posix().replace("'", "''")
placeholders = [
    "", "unknown", "unspecified", "not specified", "not known", "n/a", "na",
    "none", "null", "missing", "other (unknown)", "not applicable",
]
placeholder_sql = ", ".join("'" + value.replace("'", "''") + "'" for value in placeholders)
slots = [f"vehicle_type_code{i}" for i in range(1, 6)]
valid_slot_terms = [
    f"CASE WHEN {col} IS NOT NULL AND lower(trim(cast({col} AS VARCHAR))) NOT IN ({placeholder_sql}) AND lower(trim(cast({col} AS VARCHAR))) NOT LIKE 'unk%' THEN 1 ELSE 0 END"
    for col in slots
]
has_two_slots = "(" + " + ".join(valid_slot_terms) + ") >= 2"
con = duckdb.connect()
query = f"""
WITH population AS (
    SELECT year(crash_date) AS year, {has_two_slots} AS qualifies
    FROM read_parquet('{SOURCE}')
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
)
SELECT year, count(*) AS total_crashes,
       sum(CASE WHEN qualifies THEN 1 ELSE 0 END) AS reported_2plus_crashes
FROM population
GROUP BY year
ORDER BY year
"""
df = con.execute(query).df()
df["reported_2plus_crashes"] = df["reported_2plus_crashes"].astype("int64")
df["percent_reported_2plus"] = df["reported_2plus_crashes"] / df["total_crashes"] * 100

df[["year", "total_crashes", "reported_2plus_crashes", "percent_reported_2plus"]].to_csv(
    OUT / "values_1.csv", index=False, float_format="%.6f"
)
df[["year", "reported_2plus_crashes", "total_crashes"]].to_csv(
    OUT / "values_2.csv", index=False
)

limitation = "Reported vehicle-type entries are an incomplete proxy for vehicles involved; partial boundary years are excluded."

fig, ax = plt.subplots(figsize=(10, 5.5))
ax.plot(df["year"], df["percent_reported_2plus"], marker="o", color="#246a8d")
ax.set_title("Annual share of NYC police-reported crashes with 2+ reported vehicle types\n(complete-year crash population, 2013–2025)")
ax.set_xlabel("Crash year")
ax.set_ylabel("Crashes with 2+ reported entries (% of all crashes)")
ax.set_xticks(df["year"].astype(int))
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.01, 0.01, limitation, ha="left", va="bottom", fontsize=8, wrap=True)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=160, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.5))
ax.plot(df["year"], df["reported_2plus_crashes"], marker="o", color="#a44a3f")
ax.set_title("Annual count of NYC police-reported crashes with 2+ reported vehicle types\n(complete-year crash population, 2013–2025)")
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash rows with 2+ reported entries")
ax.set_xticks(df["year"].astype(int))
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.01, 0.01, limitation, ha="left", va="bottom", fontsize=8, wrap=True)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=160, bbox_inches="tight")
plt.close(fig)

con.close()
