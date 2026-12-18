from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN_SQL = "('', 'unknown', 'unspecified', 'not applicable', 'n/a', 'na', 'not known', '80', '1')"

factor_expr = []
for col in FACTORS:
    factor_expr.append(f"lower(trim(coalesce(\"{col}\", ''))) ")
alcohol_expr = " OR ".join(f"({expr}) = 'alcohol involvement'" for expr in factor_expr)
known_expr = " OR ".join(f"({expr}) NOT IN {UNKNOWN_SQL}" for expr in factor_expr)

con = duckdb.connect()
data = con.execute(
    f"""
    SELECT year(crash_date)::INTEGER AS year,
           count(*)::BIGINT AS total_crashes,
           count(*) FILTER (WHERE {alcohol_expr})::BIGINT AS alcohol_recorded_crashes,
           count(*) FILTER (WHERE {known_expr})::BIGINT AS eligible_crashes
    FROM read_parquet('{DATA.as_posix()}')
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year
    ORDER BY year
    """
).df()
data["alcohol_share_pct"] = 100 * data["alcohol_recorded_crashes"] / data["eligible_crashes"]

option_1 = data[["year", "alcohol_recorded_crashes", "total_crashes"]].rename(
    columns={
        "alcohol_recorded_crashes": "crashes_with_alcohol_recorded",
        "total_crashes": "all_police_reported_crashes",
    }
)
option_1.to_csv(OUT / "values_1.csv", index=False)

option_2 = data[["year", "alcohol_recorded_crashes", "eligible_crashes", "alcohol_share_pct"]].rename(
    columns={
        "alcohol_recorded_crashes": "crashes_with_alcohol_recorded",
        "eligible_crashes": "crashes_with_at_least_one_named_factor",
        "alcohol_share_pct": "alcohol_recorded_share_pct",
    }
)
option_2.to_csv(OUT / "values_2.csv", index=False, float_format="%.4f")

plt.style.use("seaborn-v0_8-whitegrid")
fig, ax = plt.subplots(figsize=(10.5, 6.2))
ax.plot(data["year"], data["alcohol_recorded_crashes"], marker="o", linewidth=2.4, color="#1f5a94")
ax.set_title("NYC crashes with alcohol explicitly recorded\nAnnual crash count | complete years 2013–2025", loc="left", weight="bold", fontsize=15, pad=15)
ax.set_xlabel("Crash year")
ax.set_ylabel("Police-reported crash rows")
ax.set_xticks(data["year"])
ax.ticklabel_format(axis="y", style="plain")
ax.text(
    0,
    -0.20,
    "Alcohol identified when any of five contributing-factor fields says ‘Alcohol Involvement’.\n"
    "Police-recorded factors may be missing or unspecified; this is not a measure of true alcohol causation.",
    transform=ax.transAxes,
    fontsize=9,
    va="top",
    color="#444444",
)
fig.subplots_adjust(bottom=0.25, top=0.84, left=0.11, right=0.97)
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10.5, 6.2))
ax.plot(data["year"], data["alcohol_share_pct"], marker="o", linewidth=2.4, color="#a4482a")
ax.set_title("Alcohol-identified share of crashes with a named factor\nNYC | complete years 2013–2025", loc="left", weight="bold", fontsize=15, pad=15)
ax.set_xlabel("Crash year")
ax.set_ylabel("Share of eligible crash rows (%)")
ax.set_xticks(data["year"])
ax.set_ylim(bottom=0)
ax.text(
    0,
    -0.20,
    "Eligible = at least one valid named contributing factor; missing/unspecified-only rows are excluded.\n"
    "Changing factor-recording completeness affects comparability; alcohol is explicit police-recorded attribution.",
    transform=ax.transAxes,
    fontsize=9,
    va="top",
    color="#444444",
)
fig.subplots_adjust(bottom=0.25, top=0.84, left=0.11, right=0.97)
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print(data.to_string(index=False))
