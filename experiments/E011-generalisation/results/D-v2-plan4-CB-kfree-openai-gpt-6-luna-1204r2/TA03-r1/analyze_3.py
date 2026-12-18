from pathlib import Path
import textwrap

import duckdb
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
path = str(PARQUET).replace("'", "''")

con = duckdb.connect()
annual = con.execute(
    f"""
    WITH yearly AS (
        SELECT year(crash_date) AS year,
               count(*) AS crash_rows,
               count(*) FILTER (
                   WHERE number_of_persons_injured IS NOT NULL
                     AND (upper(trim(coalesce(contributing_factor_vehicle_1, ''))) = 'UNSAFE SPEED'
                       OR upper(trim(coalesce(contributing_factor_vehicle_2, ''))) = 'UNSAFE SPEED'
                       OR upper(trim(coalesce(contributing_factor_vehicle_3, ''))) = 'UNSAFE SPEED'
                       OR upper(trim(coalesce(contributing_factor_vehicle_4, ''))) = 'UNSAFE SPEED'
                       OR upper(trim(coalesce(contributing_factor_vehicle_5, ''))) = 'UNSAFE SPEED')
               ) AS tagged_crash_rows,
               sum(number_of_persons_injured) FILTER (
                   WHERE number_of_persons_injured IS NOT NULL
                     AND (upper(trim(coalesce(contributing_factor_vehicle_1, ''))) = 'UNSAFE SPEED'
                       OR upper(trim(coalesce(contributing_factor_vehicle_2, ''))) = 'UNSAFE SPEED'
                       OR upper(trim(coalesce(contributing_factor_vehicle_3, ''))) = 'UNSAFE SPEED'
                       OR upper(trim(coalesce(contributing_factor_vehicle_4, ''))) = 'UNSAFE SPEED'
                       OR upper(trim(coalesce(contributing_factor_vehicle_5, ''))) = 'UNSAFE SPEED')
               ) AS injured_persons_tagged,
               sum(number_of_persons_injured) FILTER (
                   WHERE number_of_persons_injured IS NOT NULL
               ) AS injured_persons_all
        FROM read_parquet('{path}')
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
        GROUP BY year
    )
    SELECT year, crash_rows, tagged_crash_rows, injured_persons_tagged,
           injured_persons_all,
           100.0 * injured_persons_tagged / injured_persons_all AS injury_share_pct
    FROM yearly
    ORDER BY year
    """
).fetchdf()

if annual["year"].tolist() != list(range(2013, 2026)):
    raise ValueError("Expected complete-year rows for 2013 through 2025")

annual["year"] = annual["year"].astype(int)
for col in ("crash_rows", "tagged_crash_rows", "injured_persons_tagged", "injured_persons_all"):
    annual[col] = annual[col].astype(int)
annual.to_csv(OUT / "values_3.csv", index=False)

plt.style.use("seaborn-v0_8-whitegrid")
fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(annual["year"], annual["injury_share_pct"], marker="o", linewidth=2.4, color="#7b5ea7")
ax.set_title("Share of recorded injuries in NYC crashes tagged ‘Unsafe Speed’, 2013–2025", loc="left", fontsize=14, weight="bold", pad=45)
ax.text(
    0, 1.02,
    textwrap.fill(
        "Injury counts in tagged crashes / injury counts in all crashes; any of five factor fields may carry the tag. Missing factor values do not count as tags; 18 missing injury-count rows and partial 2026 are excluded. Association is not proof of causation.",
        width=125,
    ),
    transform=ax.transAxes, fontsize=8.5, color="#444444", va="bottom"
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Share of persons injured in crashes (%)")
ax.set_xticks(annual["year"])
ax.tick_params(axis="x", rotation=45)
ax.set_xlim(2012.7, 2025.3)
fig.tight_layout()
fig.savefig(OUT / "option_3.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print(annual.to_string(index=False))
