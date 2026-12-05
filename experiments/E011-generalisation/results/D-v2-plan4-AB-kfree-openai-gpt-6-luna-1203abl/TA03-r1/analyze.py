import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


START_YEAR = 2013
END_YEAR = 2025
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = ["", "UNKNOWN", "UNSPECIFIED", "NOT REPORTED", "NOT KNOWN", "N/A", "NA", "NONE", "NOT APPLICABLE"]
UNKNOWN_SQL = ", ".join("'" + value.replace("'", "''") + "'" for value in UNKNOWN)
ANY_US = " OR ".join(f"upper(trim({c})) = 'UNSAFE SPEED'" for c in FACTORS)
ANY_USABLE = " OR ".join(
    f"({c} IS NOT NULL AND upper(trim({c})) NOT IN ({UNKNOWN_SQL}))" for c in FACTORS
)
OUT = Path("./out")


def write_csv(path, fieldnames, rows):
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


con = duckdb.connect()
query = f"""
SELECT year(crash_date)::INTEGER AS year,
       count(*)::BIGINT AS total_crash_rows,
       count(*) FILTER (WHERE {ANY_US})::BIGINT AS unsafe_speed_crash_rows,
       count(*) FILTER (WHERE {ANY_USABLE})::BIGINT AS eligible_crash_rows
FROM read_parquet(?)
WHERE crash_date >= DATE '{START_YEAR}-01-01'
  AND crash_date < DATE '{END_YEAR + 1}-01-01'
GROUP BY year ORDER BY year
"""
records = con.execute(query, ["./data/crashes.parquet"]).fetchall()
expected_years = list(range(START_YEAR, END_YEAR + 1))
by_year = {int(year): (int(total), int(speeding), int(eligible)) for year, total, speeding, eligible in records}
if set(by_year) != set(expected_years):
    raise ValueError("Expected every complete year from 2013 through 2025")

count_rows = []
share_rows = []
for year in expected_years:
    total, speeding, eligible = by_year[year]
    count_rows.append({"year": year, "unsafe_speed_crash_rows": speeding, "all_crash_rows": total})
    share_rows.append(
        {
            "year": year,
            "unsafe_speed_crash_rows": speeding,
            "eligible_crash_rows": eligible,
            "share_pct": speeding / eligible * 100 if eligible else None,
        }
    )

write_csv(OUT / "values_1.csv", ["year", "unsafe_speed_crash_rows", "all_crash_rows"], count_rows)
write_csv(OUT / "values_2.csv", ["year", "unsafe_speed_crash_rows", "eligible_crash_rows", "share_pct"], share_rows)

years = [row["year"] for row in count_rows]

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(years, [row["unsafe_speed_crash_rows"] for row in count_rows], marker="o", linewidth=2.2, color="#b64b38")
ax.set_title("Recorded Unsafe Speed crashes per year\nAll NYC police-reported crash rows, 2013–2025", loc="left", fontsize=15, weight="bold", pad=16)
ax.set_ylabel("Crash rows citing Unsafe Speed")
ax.set_xlabel("Calendar year")
ax.set_xticks(years)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.125, 0.015, "Limitation: counts only reported contributing factors; 32.6% of rows have no usable factor and remain in the population.", fontsize=9, color="#444444")
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(years, [row["share_pct"] for row in share_rows], marker="o", linewidth=2.2, color="#315f8c")
ax.set_title("Share of eligible crashes citing Unsafe Speed\nPolice-reported crashes with ≥1 usable factor, 2013–2025", loc="left", fontsize=15, weight="bold", pad=16)
ax.set_ylabel("Eligible crashes citing Unsafe Speed (%)")
ax.set_xlabel("Calendar year")
ax.set_xticks(years)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.125, 0.015, "Limitation: excludes 32.6% of crash rows with no usable factor; recorded factors do not measure all speeding or exposure.", fontsize=9, color="#444444")
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
