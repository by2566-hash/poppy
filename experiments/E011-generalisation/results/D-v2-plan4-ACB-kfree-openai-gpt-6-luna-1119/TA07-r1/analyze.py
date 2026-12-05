import duckdb
import matplotlib.pyplot as plt
import pandas as pd

YEARS = list(range(2013, 2026))
OUT = "out"

con = duckdb.connect()
annual = con.execute(
    """
    WITH rush AS (
        SELECT year(crash_date) AS year,
               number_of_persons_injured AS injured,
               number_of_persons_killed AS killed
        FROM read_parquet('data/crashes.parquet')
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
          AND ((crash_time >= TIME '07:00:00' AND crash_time < TIME '10:00:00')
            OR (crash_time >= TIME '16:00:00' AND crash_time < TIME '19:00:00'))
          AND number_of_persons_injured IS NOT NULL
          AND number_of_persons_killed IS NOT NULL
    )
    SELECT year,
           count(*) AS crash_rows,
           sum(injured) AS persons_injured,
           sum(killed) AS persons_killed,
           sum(injured + killed) AS casualties,
           sum(CASE WHEN injured > 0 OR killed > 0 THEN 1 ELSE 0 END) AS crashes_with_injury_or_death
    FROM rush
    GROUP BY year
    ORDER BY year
    """
).df()
annual["year"] = annual["year"].astype(int)
annual = annual.set_index("year").reindex(YEARS).reset_index()
if annual.isna().any().any():
    raise ValueError("An expected year has no eligible crash rows or outcomes")

# Ensure the analysis denominator is exactly the final-plan population recorded
# during the data check.
checks = pd.read_csv("out/check_1.csv").set_index("fact")["value"]
for row in annual.itertuples(index=False):
    expected = int(checks[f"year_{row.year}_rush_hour_rows_with_both_outcomes_present"])
    if int(row.crash_rows) != expected:
        raise ValueError(f"Population mismatch for {row.year}: {row.crash_rows} != {expected}")

annual["persons_injured_or_killed_per_100_crashes"] = 100 * annual["casualties"] / annual["crash_rows"]
annual["crashes_with_injury_or_death_pct"] = 100 * annual["crashes_with_injury_or_death"] / annual["crash_rows"]

value1 = annual[[
    "year", "crash_rows", "persons_injured", "persons_killed", "casualties",
    "persons_injured_or_killed_per_100_crashes"
]].copy()
value1.to_csv(f"{OUT}/values_1.csv", index=False, float_format="%.4f")

value2 = annual[[
    "year", "crash_rows", "crashes_with_injury_or_death", "crashes_with_injury_or_death_pct"
]].copy()
value2.to_csv(f"{OUT}/values_2.csv", index=False, float_format="%.4f")

plt.style.use("seaborn-v0_8-whitegrid")
fig, ax = plt.subplots(figsize=(10.5, 5.6))
ax.plot(value1["year"], value1["persons_injured_or_killed_per_100_crashes"], color="#b23a48", marker="o", linewidth=2.5, markersize=5)
ax.set_title("Reported persons injured or killed per 100 NYC rush-hour crashes, 2013–2025", loc="left", fontsize=15, weight="bold", pad=22)
ax.text(0, 1.02, "Rush hour: 7–9:59 a.m. and 4–6:59 p.m.; police-reported crashes with complete outcome counts",
        transform=ax.transAxes, ha="left", va="bottom", fontsize=9.5, color="#444444")
ax.set_xlabel("Crash year")
ax.set_ylabel("Persons injured or killed per 100 crashes")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.set_ylim(bottom=0)
ax.spines[["top", "right"]].set_visible(False)
fig.text(0.01, 0.01, "Limitation: crash-level police reports do not measure risk per trip or mile; 2012 and partial 2026 excluded.", fontsize=8.5, color="#555555")
fig.tight_layout(rect=(0, 0.04, 1, 0.95))
fig.savefig(f"{OUT}/option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10.5, 5.6))
ax.plot(value2["year"], value2["crashes_with_injury_or_death_pct"], color="#315b7d", marker="o", linewidth=2.5, markersize=5)
ax.set_title("Share of NYC rush-hour crashes involving injury or death, 2013–2025", loc="left", fontsize=15, weight="bold", pad=22)
ax.text(0, 1.02, "Share of police-reported crashes with complete injury and death counts; rush hour: 7–9:59 a.m. and 4–6:59 p.m.",
        transform=ax.transAxes, ha="left", va="bottom", fontsize=9.5, color="#444444")
ax.set_xlabel("Crash year")
ax.set_ylabel("Crashes involving injury or death (%)")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.set_ylim(bottom=0)
ax.spines[["top", "right"]].set_visible(False)
fig.text(0.01, 0.01, "Limitation: crash-level police reports do not measure risk per trip or mile; 2012 and partial 2026 excluded.", fontsize=8.5, color="#555555")
fig.tight_layout(rect=(0, 0.04, 1, 0.95))
fig.savefig(f"{OUT}/option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
