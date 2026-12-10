import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


DATA = "data/crashes.parquet"
OUT = Path("out")
LOWER = "DATE '2013-01-01'"
UPPER = "DATE '2025-12-31'"
con = duckdb.connect()

# Option 1: one row is one police-reported crash; count by calendar year.
annual = con.execute(
    f"""
    SELECT extract(year FROM crash_date)::INTEGER AS year,
           count(*)::BIGINT AS crash_count
    FROM read_parquet(?)
    WHERE crash_date BETWEEN {LOWER} AND {UPPER}
    GROUP BY year
    ORDER BY year
    """,
    [DATA],
).fetchall()
with (OUT / "values_1.csv").open("w", newline="") as stream:
    writer = csv.writer(stream)
    writer.writerow(["year", "crash_count"])
    writer.writerows(annual)

fig, ax = plt.subplots(figsize=(10.5, 5.8))
years = [row[0] for row in annual]
counts = [row[1] for row in annual]
ax.plot(years, counts, marker="o", linewidth=2.2, color="#246a9b")
ax.set_xticks(years)
ax.tick_params(axis="x", rotation=45)
ax.set_ylabel("Police-reported crash records")
ax.set_xlabel("Calendar year")
ax.grid(axis="y", alpha=0.25)
ax.set_title("Police-reported crash count by year — NYC, 2013–2025", pad=34)
fig.text(
    0.5,
    0.925,
    "Counts are not risk rates; the file has no weather or traffic-exposure data.",
    ha="center",
    va="top",
    fontsize=9,
)
fig.tight_layout(rect=(0, 0, 1, 0.91))
fig.savefig(OUT / "option_1.png", dpi=160, bbox_inches="tight")
plt.close(fig)

# Option 2: retain missing borough as an explicit group; count records over all years.
boroughs = con.execute(
    f"""
    SELECT CASE
               WHEN borough IS NULL OR trim(borough) = '' THEN '[missing borough]'
               ELSE trim(borough)
           END AS borough_group,
           count(*)::BIGINT AS crash_count
    FROM read_parquet(?)
    WHERE crash_date BETWEEN {LOWER} AND {UPPER}
    GROUP BY borough_group
    ORDER BY crash_count DESC, borough_group
    """,
    [DATA],
).fetchall()
with (OUT / "values_2.csv").open("w", newline="") as stream:
    writer = csv.writer(stream)
    writer.writerow(["borough_group", "crash_count"])
    writer.writerows(boroughs)

fig, ax = plt.subplots(figsize=(10.5, 5.8))
labels = [row[0] for row in boroughs]
counts = [row[1] for row in boroughs]
ypos = list(range(len(labels)))
ax.barh(ypos, counts, color="#4d8b72")
ax.set_yticks(ypos, labels)
ax.invert_yaxis()
ax.set_xlabel("Police-reported crash records, 2013–2025")
ax.grid(axis="x", alpha=0.25)
ax.set_axisbelow(True)
ax.set_title("Police-reported crash counts by borough — NYC, 2013–2025", pad=38)
missing = next((count for label, count in boroughs if label == "[missing borough]"), 0)
total = sum(count for _, count in boroughs)
fig.text(
    0.5,
    0.925,
    f"[missing borough] is {missing:,} records ({missing / total:.1%}); no weather or exposure data, so counts are not risk rates.",
    ha="center",
    va="top",
    fontsize=9,
)
fig.tight_layout(rect=(0, 0, 1, 0.90))
fig.savefig(OUT / "option_2.png", dpi=160, bbox_inches="tight")
plt.close(fig)

print(f"Saved charts and plotted values for {len(annual)} years and {len(boroughs)} borough groups.")
