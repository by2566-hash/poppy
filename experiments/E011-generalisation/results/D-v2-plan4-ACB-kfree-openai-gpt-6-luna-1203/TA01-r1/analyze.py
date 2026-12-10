from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
DATA = str(ROOT / "data" / "crashes.parquet")

con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{DATA.replace(chr(39), chr(39) * 2)}')")

annual = con.execute(
    """
    SELECT year(crash_date) AS year,
           SUM(number_of_cyclist_injured)::BIGINT AS cyclist_injured,
           SUM(number_of_cyclist_killed)::BIGINT AS cyclist_killed,
           (SUM(number_of_cyclist_injured) + SUM(number_of_cyclist_killed))::BIGINT AS cyclist_casualties
    FROM crashes
    WHERE lower(trim(borough)) = 'queens'
      AND year(crash_date) BETWEEN 2013 AND 2025
    GROUP BY year ORDER BY year
    """
).df()
annual.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.5))
ax.plot(annual["year"], annual["cyclist_casualties"], marker="o", linewidth=2.5, color="#176b87")
ax.set_title("Police-reported cyclist casualties in Queens, 2013–2025", loc="left", weight="bold", pad=16)
ax.text(0, 1.015, "Annual count of cyclists injured and killed; complete calendar years only. No cyclist-trip denominator.",
        transform=ax.transAxes, fontsize=9, color="#4b5563", va="bottom")
ax.set_xlabel("Crash year")
ax.set_ylabel("Cyclists injured or killed (people)")
ax.set_xticks(annual["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", color="#d9e1e5", linewidth=0.8)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

shares = con.execute(
    """
    SELECT year(crash_date) AS year,
           COUNT(*)::BIGINT AS queens_crash_rows,
           COUNT(*) FILTER (WHERE number_of_cyclist_injured > 0 OR number_of_cyclist_killed > 0)::BIGINT
               AS crashes_with_cyclist_harm,
           100.0 * COUNT(*) FILTER (WHERE number_of_cyclist_injured > 0 OR number_of_cyclist_killed > 0)
               / COUNT(*) AS share_pct
    FROM crashes
    WHERE lower(trim(borough)) = 'queens'
      AND year(crash_date) BETWEEN 2013 AND 2025
    GROUP BY year ORDER BY year
    """
).df()
shares.to_csv(OUT / "values_2.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.5))
ax.plot(shares["year"], shares["share_pct"], marker="o", linewidth=2.5, color="#a44338")
ax.set_title("Share of police-reported Queens crashes recording cyclist harm, 2013–2025",
             loc="left", weight="bold", pad=16)
ax.text(0, 1.015, "A crash row qualifies with ≥1 cyclist injured or killed; denominator is all Queens crash rows, not cycling exposure.",
        transform=ax.transAxes, fontsize=9, color="#4b5563", va="bottom")
ax.set_xlabel("Crash year")
ax.set_ylabel("Queens crash rows with cyclist harm (%)")
ax.set_xticks(shares["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", color="#d9e1e5", linewidth=0.8)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
