from pathlib import Path
import json

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)

# Bus involvement is identified from any vehicle_type_code field containing
# "BUS" (case-insensitive); each crash is counted once.
query = """
WITH crash_flags AS (
    SELECT
        crash_date,
        list_contains(
            list_transform(
                [vehicle_type_code1, vehicle_type_code2, vehicle_type_code3,
                 vehicle_type_code4, vehicle_type_code5],
                x -> contains(upper(trim(coalesce(x, ''))), 'BUS')
            ),
            true
        ) AS bus_involved
    FROM read_parquet(?)
)
SELECT
    year(crash_date) AS year,
    count(*) AS all_reported_crashes,
    count(*) FILTER (WHERE bus_involved) AS bus_involved_crashes
FROM crash_flags
GROUP BY year
ORDER BY year
"""

annual = duckdb.connect().execute(query, [str(ROOT / "data/crashes.parquet")]).df()
# Exclude 2012 (data begins July 1) and 2026 (the latest available date is June 11).
annual = annual.loc[annual["year"].between(2013, 2025)].copy()
annual["bus_crash_share_pct"] = (
    annual["bus_involved_crashes"] / annual["all_reported_crashes"] * 100
)

counts = annual[["year", "bus_involved_crashes"]].copy()
counts.to_csv(OUT / "values_1.csv", index=False, float_format="%.3f")

shares = annual[["year", "bus_crash_share_pct", "bus_involved_crashes", "all_reported_crashes"]].copy()
shares.to_csv(OUT / "values_2.csv", index=False, float_format="%.3f")

plt.style.use("seaborn-v0_8-whitegrid")
fig, ax = plt.subplots(figsize=(10, 5.6))
ax.bar(counts["year"], counts["bus_involved_crashes"], color="#276FBF", width=0.72)
ax.set_title("Annual police-reported crashes involving a bus in NYC", fontsize=14, pad=14)
ax.set_xlabel("Crash year")
ax.set_ylabel("Bus-involved crashes")
ax.set_xticks(counts["year"])
ax.tick_params(axis="x", rotation=45)
ax.text(
    0.01, 0.97,
    "A crash is bus-involved if any vehicle type code contains ‘BUS’; complete years only (2013–2025).",
    transform=ax.transAxes, va="top", fontsize=8.5, color="#444444",
)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.6))
ax.plot(shares["year"], shares["bus_crash_share_pct"], marker="o", linewidth=2.2, color="#C04B32")
ax.set_title("Share of NYC reported crashes involving a bus", fontsize=14, pad=14)
ax.set_xlabel("Crash year")
ax.set_ylabel("Bus-involved crashes (% of all crashes)")
ax.set_xticks(shares["year"])
ax.tick_params(axis="x", rotation=45)
ax.text(
    0.01, 0.97,
    "Bus-involved crashes ÷ all reported crashes; complete years only (2013–2025).",
    transform=ax.transAxes, va="top", fontsize=8.5, color="#444444",
)
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

start = annual.iloc[0]
end = annual.iloc[-1]
count_change_pct = (end["bus_involved_crashes"] / start["bus_involved_crashes"] - 1) * 100
share_change_pp = end["bus_crash_share_pct"] - start["bus_crash_share_pct"]
options = {
    "options": [
        {
            "id": 1,
            "metric": "Annual number of police-reported crashes involving a bus",
            "denominator": "None; count of distinct crash records",
            "grouping": "Calendar year, complete years 2013–2025",
            "chart_type": "Bar chart",
            "reason": "Absolute counts directly answer whether the recorded number of bus-involved crashes increased over time.",
            "probability": 0.65,
            "answer": f"Bus-involved crash counts fell from {int(start['bus_involved_crashes']):,} in 2013 to {int(end['bus_involved_crashes']):,} in 2025 ({abs(count_change_pct):.1f}% lower), although they fluctuated in between.",
            "interpretation": "This framing answers whether the number of reported crashes involving a bus increased, and its chart shows fewer such crashes in 2025 than in 2013, with a mid-period peak. Counts are a direct measure of recorded crash frequency, but the data do not include bus fleet size, service, or vehicle miles, so this does not show whether a bus or mile of bus travel became more or less risky.",
        },
        {
            "id": 2,
            "metric": "Bus-involved crashes as a percentage of all police-reported crashes",
            "denominator": "All reported crashes in the same calendar year",
            "grouping": "Calendar year, complete years 2013–2025",
            "chart_type": "Line chart",
            "reason": "The yearly share puts bus-involved counts in the context of the changing total number of reported crashes.",
            "probability": 0.35,
            "answer": f"Bus-involved crashes rose from {start['bus_crash_share_pct']:.2f}% of all reported crashes in 2013 to {end['bus_crash_share_pct']:.2f}% in 2025, an increase of {share_change_pp:.2f} percentage points.",
            "interpretation": "This framing answers whether buses account for a growing share of NYC's reported crashes, and the chart shows that the share was higher in 2025 than in 2013. A share is defensible because total reported crash counts changed substantially over the period, but it is a composition measure rather than a bus crash rate and cannot establish risk per bus or per mile traveled.",
        },
    ]
}
(OUT / "options.json").write_text(json.dumps(options, indent=2) + "\n")

print(annual.to_string(index=False))
print(f"2013–2025 bus crash count change: {count_change_pct:.2f}%")
print(f"2013–2025 bus crash share change: {share_change_pp:.3f} percentage points")
