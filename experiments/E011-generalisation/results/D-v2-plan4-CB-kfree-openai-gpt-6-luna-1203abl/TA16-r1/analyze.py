from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
FACTOR_COLUMNS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]

con = duckdb.connect()
factor_test = " OR ".join(
    f"lower(trim(CAST(\"{column}\" AS VARCHAR))) LIKE '%alcohol%'"
    for column in FACTOR_COLUMNS
)
query = f"""
    SELECT
        year(crash_date)::INTEGER AS year,
        count(*)::BIGINT AS all_crashes,
        count(*) FILTER (WHERE {factor_test})::BIGINT AS crashes_with_recorded_alcohol_factor
    FROM read_parquet('{DATA.as_posix()}')
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year
    ORDER BY year
"""
df = con.execute(query).df()
expected_years = list(range(2013, 2026))
if df["year"].tolist() != expected_years:
    raise ValueError(f"Expected complete years {expected_years}; got {df['year'].tolist()}")

df["share_pct"] = df["crashes_with_recorded_alcohol_factor"] / df["all_crashes"] * 100
df[["year", "all_crashes", "crashes_with_recorded_alcohol_factor"]].to_csv(
    OUT / "values_1.csv", index=False
)
df[["year", "crashes_with_recorded_alcohol_factor", "all_crashes", "share_pct"]].to_csv(
    OUT / "values_2.csv", index=False, float_format="%.6f"
)

limitation = "Based on recorded contributing-factor labels; missing or unspecified fields do not establish alcohol absence."

fig, ax = plt.subplots(figsize=(10, 5.7))
ax.plot(df["year"], df["crashes_with_recorded_alcohol_factor"], marker="o", linewidth=2.2, color="#a6372d")
ax.set_title("Annual crashes with a recorded alcohol-related factor\nNYC police-reported crashes, complete calendar years 2013–2025", fontsize=13, pad=16)
ax.set_xlabel("Calendar year")
ax.set_ylabel("Crash rows with any recorded alcohol factor")
ax.set_xticks(df["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.5, 0.015, limitation, ha="center", fontsize=9, color="#444444")
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.7))
ax.plot(df["year"], df["share_pct"], marker="o", linewidth=2.2, color="#315f8c")
ax.set_title("Share of NYC police-reported crashes with a recorded alcohol-related factor\nAll crash rows in complete calendar years 2013–2025", fontsize=13, pad=16)
ax.set_xlabel("Calendar year")
ax.set_ylabel("Share of all crash rows (%)")
ax.set_xticks(df["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.5, 0.015, limitation, ha="center", fontsize=9, color="#444444")
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print(df.to_string(index=False, formatters={"share_pct": "{:.3f}".format}))
print(f"Saved charts and values under {OUT}")
