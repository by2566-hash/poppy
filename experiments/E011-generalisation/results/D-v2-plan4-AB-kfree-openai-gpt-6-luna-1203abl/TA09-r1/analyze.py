import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


OUT = Path("out")
DATA = "data/crashes.parquet"
SLOTS = [f"vehicle_type_code{i}" for i in range(2, 6)]
SENTINELS = ("", "unknown", "unk", "unspecified", "not reported", "not stated", "n/a", "na", "none", "null", "-", "0")

con = duckdb.connect()
sentinel_sql = ", ".join("'" + v.replace("'", "''") + "'" for v in SENTINELS)
observed = " OR ".join(
    f"lower(trim(coalesce(\"{col}\", ''))) NOT IN ({sentinel_sql})"
    for col in SLOTS
)
sql = f"""
    SELECT year(crash_date)::INTEGER AS year,
           count(*)::BIGINT AS eligible_crash_rows,
           count(*) FILTER (WHERE {observed})::BIGINT AS crashes_with_recognized_additional_vehicle_code
    FROM read_parquet('{DATA}')
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year ORDER BY year
"""
df = con.execute(sql).df()
df["share_with_recognized_additional_vehicle_code"] = (
    df["crashes_with_recognized_additional_vehicle_code"] / df["eligible_crash_rows"]
)
df["share_percent"] = df["share_with_recognized_additional_vehicle_code"] * 100

values_1 = df[["year", "crashes_with_recognized_additional_vehicle_code", "eligible_crash_rows"]].copy()
values_1.to_csv(OUT / "values_1.csv", index=False)
values_2 = df[["year", "share_with_recognized_additional_vehicle_code", "share_percent", "eligible_crash_rows", "crashes_with_recognized_additional_vehicle_code"]].copy()
values_2.to_csv(OUT / "values_2.csv", index=False)

limitations = "Recognizable code in slots 2-5 is only a reported-code proxy; blank/unknown slots may hide vehicles. Complete years 2013-2025 only; partial 2012 and 2026 excluded."

fig, ax = plt.subplots(figsize=(10, 5.6))
ax.plot(df["year"], df["crashes_with_recognized_additional_vehicle_code"], marker="o", linewidth=2.2, color="#176B87")
ax.set_title("Annual count of NYC crash rows with a reported additional vehicle type code\nPolice-reported crashes, complete calendar years 2013–2025", fontsize=13, pad=15)
ax.set_xlabel("Calendar year")
ax.set_ylabel("Crash rows")
ax.set_xticks(df["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.01, 0.015, limitations, ha="left", va="bottom", fontsize=8.5, wrap=True)
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.6))
ax.plot(df["year"], df["share_percent"], marker="o", linewidth=2.2, color="#A54A24")
ax.set_title("Annual share of NYC crash rows with a reported additional vehicle type code\nDenominator: all police-reported crashes, complete calendar years 2013–2025", fontsize=13, pad=15)
ax.set_xlabel("Calendar year")
ax.set_ylabel("Share of crash rows (%)")
ax.set_xticks(df["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.01, 0.015, limitations, ha="left", va="bottom", fontsize=8.5, wrap=True)
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
