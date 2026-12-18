from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)

con = duckdb.connect()
data_sql_path = str(DATA).replace("'", "''")
factor_terms = [
    f"regexp_matches(coalesce(contributing_factor_vehicle_{i}, ''), 'alcohol', 'i')"
    for i in range(1, 6)
]
alcohol_match = " OR ".join(factor_terms)
query = f"""
    SELECT year(crash_date) AS year,
           count(*) AS all_crash_rows,
           count(*) FILTER (WHERE {alcohol_match}) AS alcohol_recorded_crash_rows
    FROM read_parquet('{data_sql_path}')
    WHERE year(crash_date) BETWEEN 2013 AND 2025
    GROUP BY year(crash_date)
    ORDER BY year
"""
df = con.execute(query).df()
df["alcohol_share_pct"] = 100 * df["alcohol_recorded_crash_rows"] / df["all_crash_rows"]

cols = ["year", "alcohol_recorded_crash_rows", "all_crash_rows", "alcohol_share_pct"]
for option_id in (1, 2):
    df[cols].to_csv(OUT / f"values_{option_id}.csv", index=False, float_format="%.6f")

footnote = (
    "2013-2025 complete calendar years; partial 2012 and 2026 excluded. "
    "Alcohol is identified only when recorded in a contributing-factor field."
)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.bar(df["year"].astype(str), df["alcohol_recorded_crash_rows"], color="#2867a5")
ax.set_title("Annual count of NYC police-reported crashes with alcohol recorded", pad=18)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash rows")
ax.grid(axis="y", alpha=0.25)
ax.ticklabel_format(axis="y", style="plain")
fig.text(0.01, 0.01, footnote, ha="left", va="bottom", fontsize=8, wrap=True)
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(df["year"], df["alcohol_share_pct"], marker="o", linewidth=2, color="#b64b36")
ax.set_title("Annual share of NYC police-reported crashes with alcohol recorded", pad=18)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash rows with alcohol recorded (% of all crash rows)")
ax.set_xticks(df["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(alpha=0.25)
fig.text(0.01, 0.01, footnote, ha="left", va="bottom", fontsize=8, wrap=True)
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print(df[cols].to_string(index=False))
