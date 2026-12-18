import duckdb
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
DATA = str(ROOT / "data" / "crashes.parquet").replace("'", "''")
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
factor_match = " OR ".join(
    f"lower(trim(coalesce({col}, ''))) = 'driver inattention/distraction'"
    for col in FACTORS
)
usable = " OR ".join(
    f"({col} IS NOT NULL AND trim({col}) <> '' AND lower(trim({col})) NOT IN "
    "('unknown','unspecified','not reported','not known','n/a','na','none','null','-'))"
    for col in FACTORS
)

con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{DATA}')")
annual = con.execute(
    f"""
    SELECT year(crash_date) AS year,
           count(*) FILTER (WHERE ({factor_match})) AS distraction_crashes,
           count(*) FILTER (WHERE ({usable})) AS factor_reportable_crashes,
           sum(number_of_persons_injured) FILTER (
               WHERE ({factor_match}) AND number_of_persons_injured IS NOT NULL
           ) AS persons_injured_in_distraction_crashes
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year ORDER BY year
    """
).df()
con.close()

annual["distraction_share_pct"] = (
    100 * annual["distraction_crashes"] / annual["factor_reportable_crashes"]
)

values_1 = annual[["year", "distraction_crashes"]].copy()
values_1.to_csv(OUT / "values_1.csv", index=False)
fig, ax = plt.subplots(figsize=(10, 5.6))
ax.plot(values_1["year"], values_1["distraction_crashes"], marker="o", linewidth=2.2, color="#1769aa")
fig.suptitle("NYC crashes with distraction recorded as a contributing factor\nAll police-reported crashes; one crash counted once", x=0.08, y=0.975, ha="left", fontsize=13, weight="bold")
fig.text(0.08, 0.85, "Complete calendar years 2013–2025. Factor coding is incomplete; this is recorded attribution, not all distracted driving.", fontsize=9, color="#555555")
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash rows")
ax.set_xticks(values_1["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.subplots_adjust(left=0.10, right=0.98, bottom=0.17, top=0.78)
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

values_2 = annual[["year", "distraction_crashes", "factor_reportable_crashes", "distraction_share_pct"]].copy()
values_2.to_csv(OUT / "values_2.csv", index=False)
fig, ax = plt.subplots(figsize=(10, 5.6))
ax.plot(values_2["year"], values_2["distraction_share_pct"], marker="o", linewidth=2.2, color="#bd4b16")
fig.suptitle("Share of factor-reportable NYC crashes coded for distraction\nDenominator: crashes with at least one usable contributing factor", x=0.08, y=0.975, ha="left", fontsize=13, weight="bold")
fig.text(0.08, 0.85, "Complete calendar years 2013–2025. Missing/unknown factor rows are excluded; coded factors may not capture all distraction.", fontsize=9, color="#555555")
ax.set_xlabel("Crash year")
ax.set_ylabel("Share of reportable crashes (%)")
ax.set_xticks(values_2["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.subplots_adjust(left=0.10, right=0.98, bottom=0.17, top=0.78)
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

values_3 = annual[["year", "persons_injured_in_distraction_crashes"]].copy()
values_3["persons_injured_in_distraction_crashes"] = values_3["persons_injured_in_distraction_crashes"].astype("int64")
values_3.to_csv(OUT / "values_3.csv", index=False)
fig, ax = plt.subplots(figsize=(10, 5.6))
ax.plot(values_3["year"], values_3["persons_injured_in_distraction_crashes"], marker="o", linewidth=2.2, color="#538135")
fig.suptitle("People recorded injured in distraction-coded NYC crashes\nCrash-level number_of_persons_injured summed once per crash", x=0.08, y=0.975, ha="left", fontsize=13, weight="bold")
fig.text(0.08, 0.85, "Complete calendar years 2013–2025. Factor coding is incomplete; one flagged crash with a missing injury count is excluded.", fontsize=9, color="#555555")
ax.set_xlabel("Crash year")
ax.set_ylabel("Recorded persons injured")
ax.set_xticks(values_3["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.subplots_adjust(left=0.10, right=0.98, bottom=0.17, top=0.78)
fig.savefig(OUT / "option_3.png", dpi=180, bbox_inches="tight")
plt.close(fig)
