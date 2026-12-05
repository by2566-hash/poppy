import csv
import re
from collections import defaultdict
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = {"", "unknown", "unspecified", "not known", "not reported", "not applicable", "n/a", "na", "null", "none"}
YEARS = range(2013, 2026)


def usable(value):
    if value is None:
        return False
    value = str(value).strip()
    return bool(value) and value.lower() not in UNKNOWN and not re.fullmatch(r"[0-9]+", value)


con = duckdb.connect()
fields = ", ".join(FACTORS)
rows = con.execute(
    f"SELECT year(crash_date) AS year, {fields} FROM read_parquet('{PARQUET}') "
    "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
).fetchall()

annual = defaultdict(lambda: {"all_crashes": 0, "eligible_crashes": 0, "speeding_crashes": 0})
for row in rows:
    year, *factors = row
    stats = annual[int(year)]
    stats["all_crashes"] += 1
    if any(usable(value) for value in factors):
        stats["eligible_crashes"] += 1
    if any(value is not None and str(value).strip().lower() == "unsafe speed" for value in factors):
        stats["speeding_crashes"] += 1

data = []
for year in YEARS:
    stats = annual[year]
    eligible = stats["eligible_crashes"]
    data.append({
        "year": year,
        "all_crashes": stats["all_crashes"],
        "eligible_crashes": eligible,
        "crashes_with_unsafe_speed_factor": stats["speeding_crashes"],
        "unsafe_speed_share_of_eligible_crashes_pct": 100 * stats["speeding_crashes"] / eligible if eligible else None,
    })

with (OUT / "values_1.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["year", "all_crashes", "crashes_with_unsafe_speed_factor"])
    writer.writeheader()
    writer.writerows({k: d[k] for k in writer.fieldnames} for d in data)

with (OUT / "values_2.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["year", "eligible_crashes", "crashes_with_unsafe_speed_factor", "unsafe_speed_share_of_eligible_crashes_pct"])
    writer.writeheader()
    writer.writerows({k: d[k] for k in writer.fieldnames} for d in data)

plt.rcParams.update({"font.size": 10, "axes.titlesize": 12, "axes.labelsize": 10})

fig, ax = plt.subplots(figsize=(10, 5.5))
ax.plot([d["year"] for d in data], [d["crashes_with_unsafe_speed_factor"] for d in data], marker="o", linewidth=2.2, color="#c43c39")
ax.axvline(2015.5, color="#666666", linestyle="--", linewidth=1.2)
ax.text(2015.65, ax.get_ylim()[1] * 0.94, "factor-recording break", color="#555555", fontsize=9, va="top")
ax.set_xticks(list(YEARS))
ax.set_xlabel("Crash year")
ax.set_ylabel("Police-reported crash rows")
ax.grid(axis="y", alpha=0.25)
ax.set_title("Annual count of NYC crashes recorded with an ‘Unsafe Speed’ factor\nAll police-reported crashes; one row per crash")
fig.text(0.5, 0.015, "Factor 1 reporting changes sharply in 2015–2016; these counts are not exposure-adjusted and may miss crashes with unusable factors.", ha="center", fontsize=8.5)
fig.tight_layout(rect=(0, 0.055, 1, 0.98))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.5))
ax.plot([d["year"] for d in data], [d["unsafe_speed_share_of_eligible_crashes_pct"] for d in data], marker="o", linewidth=2.2, color="#315f9b")
ax.axvline(2015.5, color="#666666", linestyle="--", linewidth=1.2)
ax.text(2015.65, ax.get_ylim()[1] * 0.94, "factor-recording break", color="#555555", fontsize=9, va="top")
ax.set_xticks(list(YEARS))
ax.set_xlabel("Crash year")
ax.set_ylabel("Crashes with Unsafe Speed factor (%)")
ax.grid(axis="y", alpha=0.25)
ax.set_title("Share of factor-classifiable NYC crashes recorded with ‘Unsafe Speed’\nDenominator: crashes with at least one usable contributing-factor entry")
fig.text(0.5, 0.015, "Factor 1 reporting changes sharply in 2015–2016; crashes with all five factors unusable are excluded.", ha="center", fontsize=8.5)
fig.tight_layout(rect=(0, 0.055, 1, 0.98))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print(data)
